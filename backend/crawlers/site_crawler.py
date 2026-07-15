import asyncio
import logging
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Set, Tuple
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from backend.database.session import SessionLocal
from backend.models.crawl_job import CrawlJob
from backend.models.page import InternalLink, Page, SchemaMarkup
from backend.models.website import Website
from backend.recommendations.engine import RecommendationEngine

logger = logging.getLogger(__name__)


def extract_schema_types(data: Any) -> List[str]:
    """Recursively extracts @type properties from structured JSON-LD data."""
    types = []
    if isinstance(data, dict):
        if "@type" in data:
            val = data["@type"]
            if isinstance(val, str):
                types.append(val)
            elif isinstance(val, list):
                types.extend([v for v in val if isinstance(v, str)])
        for value in data.values():
            types.extend(extract_schema_types(value))
    elif isinstance(data, list):
        for item in data:
            types.extend(extract_schema_types(item))
    return types


class SiteCrawler:
    """Asynchronous Website Crawler with robots.txt, sitemaps, on-page assets extraction, and DB persistence."""

    def __init__(
        self,
        website_id: int,
        job_id: int,
        max_pages: int = 100,
        concurrency: int = 5,
        timeout: float = 10.0,
    ):
        self.website_id = website_id
        self.job_id = job_id
        self.max_pages = max_pages
        self.concurrency = concurrency
        self.timeout = timeout

        # Internal state
        self.domain: str = ""
        self.start_url: str = ""
        self.robots_disallowed: List[re.Pattern] = []
        self.sitemaps_discovered: List[str] = []

        # Queues and records
        self.queued_urls: Set[str] = set()
        self.crawled_data: Dict[str, Dict[str, Any]] = {}
        self.discovered_internal_links: List[Tuple[str, str, str, bool]] = (
            []
        )  # (source, target, anchor, is_nofollow)

    def is_disallowed(self, url: str) -> bool:
        """Checks if a URL path is disallowed by parsed robots.txt rules."""
        path = urlparse(url).path
        for pattern in self.robots_disallowed:
            if pattern.match(path):
                return True
        return False

    def clean_url(self, url: str) -> str:
        """Cleans and normalizes URLs by stripping fragments and trailing whitespace."""
        parsed = urlparse(url.strip())
        # Strip fragment
        cleaned = parsed._replace(fragment="").geturl()
        return cleaned

    def is_internal(self, url: str) -> bool:
        """Determines if a URL is internal (belongs to the tracked website domain)."""
        parsed_url = urlparse(url)
        netloc = parsed_url.netloc.lower()
        if not netloc:
            return True  # relative links are internal
        return self.domain in netloc or netloc in self.domain

    async def fetch_robots_txt(self, client: httpx.AsyncClient):
        """Fetches and parses robots.txt for disallowed paths and sitemaps."""
        robots_url = f"{self.start_url}/robots.txt"
        try:
            res = await client.get(robots_url, timeout=self.timeout)
            if res.status_code == 200:
                lines = res.text.splitlines()
                user_agent_all = False
                for line in lines:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue

                    # Track User-Agent
                    if line.lower().startswith("user-agent:"):
                        ua = line.split(":", 1)[1].strip()
                        user_agent_all = ua == "*"

                    # If active user-agent is *, look at Disallow
                    elif line.lower().startswith("disallow:") and user_agent_all:
                        rule = line.split(":", 1)[1].strip()
                        if rule:
                            # Convert simple glob patterns to regex
                            regex_rule = rule.replace("*", ".*").replace("?", "\\?")
                            try:
                                self.robots_disallowed.append(
                                    re.compile(f"^{regex_rule}")
                                )
                            except re.error:
                                pass

                    # Look for Sitemap URLs
                    elif line.lower().startswith("sitemap:"):
                        sitemap_url = line.split(":", 1)[1].strip()
                        if sitemap_url:
                            self.sitemaps_discovered.append(sitemap_url)
                logger.info(
                    f"Fetched robots.txt. Disallowed patterns: {len(self.robots_disallowed)}, Sitemaps: {len(self.sitemaps_discovered)}"
                )
        except Exception as e:
            logger.warning(f"Failed to fetch robots.txt at {robots_url}: {str(e)}")

    async def fetch_sitemaps(self, client: httpx.AsyncClient):
        """Asynchronously parses sitemaps to discover candidate URLs."""
        # Check standard sitemap path if none found in robots.txt
        sitemaps = (
            self.sitemaps_discovered
            if self.sitemaps_discovered
            else [f"{self.start_url}/sitemap.xml"]
        )
        for sitemap_url in sitemaps:
            try:
                res = await client.get(sitemap_url, timeout=self.timeout)
                if res.status_code == 200:
                    # Simple regex matching for <loc>...</loc> URLs
                    urls = re.findall(r"<loc>(.*?)</loc>", res.text)
                    for u in urls:
                        u_cleaned = self.clean_url(u)
                        if self.is_internal(u_cleaned) and not self.is_disallowed(
                            u_cleaned
                        ):
                            self.queued_urls.add(u_cleaned)
                    logger.info(
                        f"Discovered {len(urls)} URLs from sitemap {sitemap_url}"
                    )
            except Exception as e:
                logger.warning(f"Failed to fetch sitemap {sitemap_url}: {str(e)}")

    async def crawl_page(self, url: str, client: httpx.AsyncClient) -> Dict[str, Any]:
        """Fetches, parses, and collects assets for a single webpage."""
        start_time = time.time()
        page_data = {
            "url": url,
            "status_code": 0,
            "title": None,
            "meta_description": None,
            "h1": None,
            "h2s": [],
            "canonical": None,
            "word_count": 0,
            "external_links": [],
            "images": [],
            "schemas": [],
            "last_modified": None,
            "response_time": 0.0,
        }

        try:
            # We want to follow redirects to accurately map final status code
            res = await client.get(url, timeout=self.timeout, follow_redirects=True)
            page_data["status_code"] = res.status_code
            page_data["response_time"] = round(time.time() - start_time, 4)

            # Extract last modified header
            if "last-modified" in res.headers:
                page_data["last_modified"] = res.headers["last-modified"]

            if res.status_code == 200:
                html = res.text
                soup = BeautifulSoup(html, "html.parser")

                # Title
                if soup.title and soup.title.string:
                    page_data["title"] = soup.title.string.strip()

                # Meta Description
                meta_desc = soup.find(
                    "meta", attrs={"name": "description"}
                ) or soup.find("meta", attrs={"property": "og:description"})
                if meta_desc and meta_desc.get("content"):
                    page_data["meta_description"] = meta_desc.get("content").strip()

                # H1
                h1 = soup.find("h1")
                if h1:
                    page_data["h1"] = h1.get_text().strip()

                # H2s
                page_data["h2s"] = [
                    h2.get_text().strip() for h2 in soup.find_all("h2") if h2.get_text()
                ]

                # Canonical URL
                canonical_link = soup.find("link", rel="canonical")
                if canonical_link and canonical_link.get("href"):
                    page_data["canonical"] = canonical_link.get("href").strip()

                # Word Count
                if soup.body:
                    text_content = soup.body.get_text()
                    words = text_content.split()
                    page_data["word_count"] = len(words)

                # Schema markup (JSON-LD)
                schema_scripts = soup.find_all("script", type="application/ld+json")
                for script in schema_scripts:
                    if script.string:
                        import json

                        try:
                            schema_json = json.loads(script.string.strip())
                            schema_types = extract_schema_types(schema_json)
                            page_data["schemas"].append(
                                {"types": schema_types, "json": schema_json}
                            )
                        except Exception:
                            pass

                # Images & Alt Text
                for img in soup.find_all("img"):
                    img_src = img.get("src")
                    if img_src:
                        img_abs_url = urljoin(url, img_src)
                        img_alt = img.get("alt")
                        page_data["images"].append(
                            {
                                "url": img_abs_url,
                                "alt": img_alt.strip() if img_alt is not None else None,
                            }
                        )

                # Links extraction
                for a in soup.find_all("a", href=True):
                    href = a["href"].strip()
                    if not href or href.startswith(
                        ("#", "mailto:", "tel:", "javascript:")
                    ):
                        continue

                    full_link = self.clean_url(urljoin(url, href))
                    anchor_text = a.get_text().strip()
                    is_nofollow = "nofollow" in a.get("rel", [])

                    if self.is_internal(full_link):
                        self.discovered_internal_links.append(
                            (url, full_link, anchor_text, is_nofollow)
                        )
                        # Return to queue
                        if (
                            full_link not in self.crawled_data
                            and full_link not in self.queued_urls
                        ):
                            self.queued_urls.add(full_link)
                    else:
                        page_data["external_links"].append(full_link)

        except httpx.HTTPStatusError as e:
            page_data["status_code"] = e.response.status_code
            page_data["response_time"] = round(time.time() - start_time, 4)
        except Exception as e:
            logger.warning(f"Error crawling {url}: {str(e)}")
            page_data["status_code"] = 0
            page_data["response_time"] = round(time.time() - start_time, 4)

        return page_data

    async def execute_crawl(self):
        """Main orchestrator for concurrent crawler loop and persistence."""
        db = SessionLocal()
        try:
            # 1. Load website configuration
            website = db.query(Website).filter(Website.id == self.website_id).first()
            if not website:
                raise ValueError(f"Website with ID {self.website_id} not found.")

            self.domain = website.domain.strip()
            self.start_url = f"https://{self.domain}"

            # Update job status to running
            job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
            if job:
                job.status = "running"
                job.started_at = datetime.utcnow()
                db.commit()

            # 2. Setup HTTP Client
            headers = {
                "User-Agent": "ZugaMissionControlCrawler/1.0 (+https://zugafitness.com)"
            }
            async with httpx.AsyncClient(
                headers=headers, follow_redirects=True, timeout=self.timeout
            ) as client:
                # Discover rules and sitemaps
                await self.fetch_robots_txt(client)
                await self.fetch_sitemaps(client)

                # Initialize crawl queue with homepage
                homepage = self.clean_url(self.start_url)
                if homepage not in self.queued_urls:
                    self.queued_urls.add(homepage)

                sem = asyncio.Semaphore(self.concurrency)

                async def sem_crawl(target_url: str):
                    async with sem:
                        return await self.crawl_page(target_url, client)

                # Queue consumer loop
                while self.queued_urls and len(self.crawled_data) < self.max_pages:
                    # Select batch of URLs to fetch concurrently
                    batch = list(self.queued_urls)[: self.concurrency]
                    for b_url in batch:
                        self.queued_urls.remove(b_url)

                    # Filter out disallowed or already crawled
                    to_crawl = []
                    for b_url in batch:
                        if b_url in self.crawled_data:
                            continue
                        if self.is_disallowed(b_url):
                            # Record as disallowed with status 403 or skip
                            self.crawled_data[b_url] = {
                                "url": b_url,
                                "status_code": 403,
                                "title": "Blocked by robots.txt",
                                "meta_description": None,
                                "h1": None,
                                "h2s": [],
                                "canonical": None,
                                "word_count": 0,
                                "external_links": [],
                                "images": [],
                                "schemas": [],
                                "last_modified": None,
                                "response_time": 0.0,
                            }
                            continue
                        to_crawl.append(b_url)

                    if not to_crawl:
                        continue

                    # Execute batch
                    tasks = [sem_crawl(url) for url in to_crawl]
                    results = await asyncio.gather(*tasks)

                    for res in results:
                        self.crawled_data[res["url"]] = res

                    # Update real-time CrawlJob stats
                    job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
                    if job:
                        total_found = len(self.crawled_data) + len(self.queued_urls)
                        job.total_pages = total_found
                        job.remaining_pages = max(
                            0, total_found - len(self.crawled_data)
                        )
                        db.commit()

            # 3. Save Crawled Pages to Database
            url_to_page_id: Dict[str, int] = {}
            today = datetime.utcnow()

            for url, data in self.crawled_data.items():
                is_indexable = data["status_code"] == 200 and not self.is_disallowed(
                    url
                )

                # Check for existing page record
                page_db = (
                    db.query(Page)
                    .filter(Page.website_id == self.website_id, Page.url == url)
                    .first()
                )

                if page_db:
                    page_db.status_code = data["status_code"]
                    page_db.meta_title = data["title"]
                    page_db.meta_description = data["meta_description"]
                    page_db.h1_header = data["h1"]
                    page_db.word_count = data["word_count"]
                    page_db.is_indexable = is_indexable
                    page_db.canonical_url = data["canonical"]
                    page_db.last_modified = data["last_modified"]
                    page_db.response_time = data["response_time"]
                    page_db.last_crawled_at = today
                    page_db.h2s = data["h2s"]
                    page_db.external_links = data["external_links"]
                    page_db.images_data = data["images"]
                else:
                    page_db = Page(
                        website_id=self.website_id,
                        url=url,
                        status_code=data["status_code"],
                        meta_title=data["title"],
                        meta_description=data["meta_description"],
                        h1_header=data["h1"],
                        word_count=data["word_count"],
                        is_indexable=is_indexable,
                        canonical_url=data["canonical"],
                        last_modified=data["last_modified"],
                        response_time=data["response_time"],
                        last_crawled_at=today,
                        h2s=data["h2s"],
                        external_links=data["external_links"],
                        images_data=data["images"],
                    )
                    db.add(page_db)

                db.flush()
                url_to_page_id[url] = page_db.id

                # Save JSON-LD Schema Markups
                # Clear existing schema markups for this page
                db.query(SchemaMarkup).filter(
                    SchemaMarkup.page_id == page_db.id
                ).delete()

                for s in data["schemas"]:
                    if s["types"]:
                        # Join all schema types for listing
                        primary_type = ", ".join(s["types"])
                        schema_rec = SchemaMarkup(
                            page_id=page_db.id,
                            schema_type=primary_type[:100],  # trim if needed
                            json_data=s["json"],
                        )
                        db.add(schema_rec)

            db.commit()

            # 4. Save Internal Link relationships
            # Clear existing internal links for this website to prevent duplicating
            db.query(InternalLink).filter(
                InternalLink.website_id == self.website_id
            ).delete()

            for (
                source_url,
                target_url,
                anchor,
                is_nofollow,
            ) in self.discovered_internal_links:
                src_id = url_to_page_id.get(source_url)
                tgt_id = url_to_page_id.get(target_url)
                if src_id and tgt_id:
                    # Avoid identical self-loops or duplicate record insertion in the same crawl run
                    link_rec = InternalLink(
                        website_id=self.website_id,
                        source_page_id=src_id,
                        target_page_id=tgt_id,
                        anchor_text=anchor[:512] if anchor else "",
                        is_nofollow=is_nofollow,
                    )
                    db.add(link_rec)

            db.commit()

            # 5. Compute and update page inlink and outlink metrics
            for _url, page_id in url_to_page_id.items():
                inlinks_count = (
                    db.query(InternalLink)
                    .filter(InternalLink.target_page_id == page_id)
                    .count()
                )
                outlinks_count = (
                    db.query(InternalLink)
                    .filter(InternalLink.source_page_id == page_id)
                    .count()
                )

                page_db = db.query(Page).filter(Page.id == page_id).first()
                if page_db:
                    page_db.inlinks_count = inlinks_count
                    page_db.outlinks_count = outlinks_count
            db.commit()

            # 6. Update Job status to completed
            job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
            if job:
                job.status = "completed"
                job.remaining_pages = 0
                job.finished_at = datetime.utcnow()
                db.commit()

            # 7. Automatically trigger RecommendationEngine upon successful completion!
            RecommendationEngine().generate_recommendations(
                session=db, website_id=self.website_id, persist=True
            )

        except Exception as e:
            logger.error(f"Error during crawler execution: {str(e)}", exc_info=True)
            job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
            if job:
                job.status = "failed"
                job.finished_at = datetime.utcnow()
                db.commit()
            raise e
        finally:
            db.close()


def run_crawler_sync(website_id: int, job_id: int, max_pages: int = 100):
    """Bridge for running the async crawl loop inside standard synchronous execution context."""
    crawler = SiteCrawler(website_id=website_id, job_id=job_id, max_pages=max_pages)
    asyncio.run(crawler.execute_crawl())
