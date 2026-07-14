import asyncio
import json
import logging
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from backend.database.session import SessionLocal
from backend.models.page import (
    CrawlJob,
    InternalLink,
    Page,
    PageExternalLink,
    PageImage,
    SchemaMarkup,
)
from backend.models.website import Website

logger = logging.getLogger("crawler")


class AsyncWebsiteCrawler:
    """Asynchronous, high-performance website crawler with robots.txt compliance and progress tracking."""

    def __init__(
        self,
        website_id: int,
        crawl_job_id: int,
        start_url: str,
        max_pages: int = 500,
        max_depth: int = 5,
        concurrency: int = 10,
        user_agent: str = "ZugaSEO-Crawler/1.0",
    ):
        self.website_id = website_id
        self.crawl_job_id = crawl_job_id
        self.start_url = self.normalize_url(start_url)
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.concurrency = concurrency
        self.user_agent = user_agent

        # Extract root domain and allowed hostnames
        parsed_start = urlparse(self.start_url)
        self.base_scheme = parsed_start.scheme or "https"
        self.root_domain = self.get_root_domain(parsed_start.netloc)
        self.allowed_netlocs = {parsed_start.netloc}

        # Thread-safe tracking structures
        self.visited_urls = set()
        self.queued_urls = set()
        self.url_queue = asyncio.Queue()
        self.robots_parser = None
        self.robots_blocked_homepage = False

        # In-memory storage for topological processing (to avoid premature/duplicate DB inserts of links)
        # We save pages, images, external links, schemas, and links dynamically or at the end.
        self.lock = asyncio.Lock()
        self.pages_count = 0

    @staticmethod
    def get_root_domain(netloc: str) -> str:
        """Helper to get the root domain from a netloc (e.g. blog.example.com -> example.com)."""
        parts = netloc.split(".")
        if len(parts) >= 2:
            return ".".join(parts[-2:])
        return netloc

    def is_internal(self, url: str) -> bool:
        """Determines if a URL is internal (belongs to the same root domain or its subdomains)."""
        try:
            parsed = urlparse(url)
            if not parsed.netloc:
                return True  # relative URL
            netloc_root = self.get_root_domain(parsed.netloc)
            return netloc_root == self.root_domain
        except Exception:
            return False

    def normalize_url(self, url: str, base_url: str = None) -> str:
        """Normalizes a URL to prevent duplicate crawling and loops."""
        if base_url:
            url = urljoin(base_url, url)
        parsed = urlparse(url)
        # Force scheme if missing
        scheme = parsed.scheme or self.base_scheme
        netloc = parsed.netloc.lower()
        path = parsed.path

        # Normalize path: remove trailing slash unless it's root
        if path != "/" and path.endswith("/"):
            path = path[:-1]

        # Reconstruct without fragment
        normalized = f"{scheme}://{netloc}{path}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        return normalized

    async def fetch_robots_txt(self, client: httpx.AsyncClient):
        """Fetches and parses robots.txt for the domain."""
        parsed = urlparse(self.start_url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        self.robots_parser = RobotFileParser()
        try:
            response = await client.get(robots_url, timeout=5.0)
            if response.status_code == 200:
                self.robots_parser.parse(response.text.splitlines())
                # Check if homepage itself is blocked
                if not self.robots_parser.can_fetch(self.user_agent, self.start_url):
                    self.robots_blocked_homepage = True
                    logger.warning(f"robots.txt blocks the crawl of start URL: {self.start_url}")
            else:
                self.robots_parser = None
        except Exception as e:
            logger.warning(f"Could not fetch robots.txt from {robots_url}: {e}")
            self.robots_parser = None

    async def discover_sitemap_urls(self, client: httpx.AsyncClient) -> list[str]:
        """Attempts to discover URLs from sitemap.xml."""
        sitemaps = []
        if self.robots_parser:
            sitemaps = self.robots_parser.site_maps() or []

        if not sitemaps:
            parsed = urlparse(self.start_url)
            sitemaps = [f"{parsed.scheme}://{parsed.netloc}/sitemap.xml"]

        discovered_urls = []
        for sitemap_url in sitemaps:
            try:
                response = await client.get(sitemap_url, timeout=10.0)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "xml")
                    locs = soup.find_all("loc")
                    for loc in locs:
                        loc_text = loc.get_text().strip()
                        if self.is_internal(loc_text):
                            discovered_urls.append(self.normalize_url(loc_text))
            except Exception as e:
                logger.warning(f"Could not parse sitemap from {sitemap_url}: {e}")
        return discovered_urls

    def is_crawlable(self, url: str) -> bool:
        """Checks if URL is allowed to be crawled based on robots.txt rules."""
        if not self.robots_parser:
            return True
        return self.robots_parser.can_fetch(self.user_agent, url)

    async def update_job_status(
        self,
        status: str,
        error_msg: str = None,
        warning_msg: str = None,
        pages_remaining: int = 0,
    ):
        """Thread-safe state update of the CrawlJob in database."""
        async with self.lock:
            db = SessionLocal()
            try:
                job = db.query(CrawlJob).filter(CrawlJob.id == self.crawl_job_id).first()
                if job:
                    job.status = status
                    job.pages_crawled = self.pages_count
                    job.pages_remaining = pages_remaining
                    total = self.pages_count + pages_remaining
                    job.percentage = (self.pages_count / total * 100.0) if total > 0 else 0.0
                    if error_msg:
                        job.error_message = error_msg
                    if warning_msg:
                        if job.warning_message:
                            job.warning_message += f" | {warning_msg}"
                        else:
                            job.warning_message = warning_msg
                    if status == "completed" or status == "failed" or status == "cancelled":
                        job.completed_at = datetime.utcnow()
                    db.commit()
            except Exception as e:
                logger.error(f"Error updating crawl job status: {e}")
            finally:
                db.close()

    async def save_page_data(
        self,
        url: str,
        status_code: int,
        response_time: float,
        last_modified: str,
        soup: BeautifulSoup,
    ) -> Page:
        """Parses page DOM and stores the normalized page data in the database."""
        # 1. Base Meta Data Extraction
        meta_title = None
        if soup.title and soup.title.string:
            meta_title = soup.title.string.strip()[:512]
        else:
            og_title = soup.find("meta", property="og:title")
            if og_title and og_title.get("content"):
                meta_title = og_title.get("content").strip()[:512]

        meta_description = None
        desc_tag = soup.find("meta", attrs={"name": "description"})
        if desc_tag and desc_tag.get("content"):
            meta_description = desc_tag.get("content").strip()[:1024]
        else:
            og_desc = soup.find("meta", property="og:description")
            if og_desc and og_desc.get("content"):
                meta_description = og_desc.get("content").strip()[:1024]

        h1_header = None
        h1_tag = soup.find("h1")
        if h1_tag:
            h1_header = h1_tag.get_text().strip()[:512]

        h2_headers = []
        for h2 in soup.find_all("h2"):
            h2_text = h2.get_text().strip()
            if h2_text:
                h2_headers.append(h2_text[:512])

        canonical_url = None
        canon_tag = soup.find("link", rel="canonical")
        if canon_tag and canon_tag.get("href"):
            canonical_url = self.normalize_url(canon_tag.get("href"), url)

        # Extract structured schema (JSON-LD) FIRST before decomposing elements for word count
        schemas_data = []
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                js_content = script.string
                if js_content:
                    parsed_json = json.loads(js_content.strip())
                    schemas_data.append(parsed_json)
            except Exception:
                pass

        # Word count calculation
        # Decompose non-readable text elements (on a copy or directly if we've already parsed schemas)
        # Since we've parsed schemas, we can directly decompose the soup.
        for s in soup(["script", "style", "noscript", "iframe", "svg", "head"]):
            s.decompose()
        visible_text = soup.get_text()
        words = visible_text.split()
        word_count = len(words)

        # Check indexability (robots meta tag)
        is_indexable = True
        robots_meta = soup.find("meta", attrs={"name": "robots"})
        if robots_meta and robots_meta.get("content"):
            content = robots_meta.get("content").lower()
            if "noindex" in content:
                is_indexable = False

        # Build Page record inside a synchronous session
        db = SessionLocal()
        try:
            # Upsert the Page
            db_page = db.query(Page).filter(Page.website_id == self.website_id, Page.url == url).first()
            if not db_page:
                db_page = Page(website_id=self.website_id, url=url)
                db.add(db_page)
                db.flush()

            db_page.status_code = status_code
            db_page.meta_title = meta_title
            db_page.meta_description = meta_description
            db_page.h1_header = h1_header
            db_page.h2_headers = h2_headers
            db_page.word_count = word_count
            db_page.is_indexable = is_indexable
            db_page.last_crawled_at = datetime.utcnow()
            db_page.canonical_url = canonical_url
            db_page.response_time = response_time
            db_page.last_modified = last_modified

            # Delete old cascading images and external links to avoid duplicates upon re-crawl
            db.query(PageImage).filter(PageImage.page_id == db_page.id).delete()
            db.query(PageExternalLink).filter(PageExternalLink.page_id == db_page.id).delete()
            db.query(SchemaMarkup).filter(SchemaMarkup.page_id == db_page.id).delete()

            # Save Images
            for img in soup.find_all("img"):
                src = img.get("src")
                if src:
                    abs_src = self.normalize_url(src, url)[:2048]
                    alt = img.get("alt", "").strip()
                    db_img = PageImage(page_id=db_page.id, url=abs_src, alt_text=alt[:1024] if alt else None)
                    db.add(db_img)

            # Save External Links and collect targets
            external_links_count = 0
            for a in soup.find_all("a"):
                href = a.get("href")
                if href:
                    abs_href = self.normalize_url(href, url)
                    anchor = a.get_text().strip()[:512]
                    if not self.is_internal(abs_href):
                        db_ext = PageExternalLink(page_id=db_page.id, url=abs_href[:2048], anchor_text=anchor)
                        db.add(db_ext)
                        external_links_count += 1

            db_page.outlinks_count = external_links_count

            # Save multiple schemas
            for schema_item in schemas_data:
                # Resolve list of dicts, or single dict
                items = schema_item if isinstance(schema_item, list) else [schema_item]
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    schema_type = item.get("@type", "Unknown")
                    if isinstance(schema_type, list):
                        schema_type = ",".join([str(t) for t in schema_type])
                    else:
                        schema_type = str(schema_type)

                    db_schema = SchemaMarkup(
                        page_id=db_page.id,
                        schema_type=schema_type[:100],
                        json_data=item,
                    )
                    db.add(db_schema)

            db.commit()
            db.refresh(db_page)
            return db_page
        except Exception as e:
            logger.error(f"Error saving page {url}: {e}")
            db.rollback()
            raise e
        finally:
            db.close()

    async def save_internal_links_relations(self, source_page_id: int, internal_links_list: list[dict]):
        """Saves internal link topological structures."""
        db = SessionLocal()
        try:
            # To prevent duplication, delete existing internal links originating from this page
            db.query(InternalLink).filter(InternalLink.source_page_id == source_page_id).delete()

            for link in internal_links_list:
                # Find target page record
                target_url = link["url"]
                target_page = db.query(Page).filter(Page.website_id == self.website_id, Page.url == target_url).first()
                if not target_page:
                    # Create target page stub if it does not exist yet (to be crawled later, or representing a non-200/broken internal page)
                    target_page = Page(
                        website_id=self.website_id,
                        url=target_url,
                        status_code=None,
                        is_indexable=True,
                    )
                    db.add(target_page)
                    db.flush()

                db_link = InternalLink(
                    website_id=self.website_id,
                    source_page_id=source_page_id,
                    target_page_id=target_page.id,
                    anchor_text=link["anchor"],
                    is_nofollow=link["nofollow"],
                )
                db.add(db_link)

            db.commit()
        except Exception as e:
            logger.error(f"Error saving internal links for page {source_page_id}: {e}")
            db.rollback()
        finally:
            db.close()

    async def worker(self, client: httpx.AsyncClient):
        """Worker task processing URLs from queue."""
        while True:
            try:
                queue_item = await self.url_queue.get()
            except asyncio.CancelledError:
                break

            if queue_item is None:
                self.url_queue.task_done()
                break

            url, depth = queue_item

            # Skip if already visited
            async with self.lock:
                if url in self.visited_urls:
                    self.url_queue.task_done()
                    continue
                self.visited_urls.add(url)
                self.pages_count += 1

            # Crawl decision based on robots.txt and depth limits
            if depth > self.max_depth or self.pages_count > self.max_pages:
                self.url_queue.task_done()
                continue

            if not self.is_crawlable(url):
                # Save as disallowed page in Page DB
                db = SessionLocal()
                try:
                    db_page = db.query(Page).filter(Page.website_id == self.website_id, Page.url == url).first()
                    if not db_page:
                        db_page = Page(
                            website_id=self.website_id,
                            url=url,
                            status_code=403,
                            is_indexable=False,
                        )
                        db.add(db_page)
                        db.commit()
                except Exception as e:
                    logger.error(f"Error recording robots-blocked page: {e}")
                finally:
                    db.close()

                self.url_queue.task_done()
                continue

            # HTTP Fetch
            logger.info(f"Crawling: {url} (Depth: {depth})")
            start_time = time.time()
            try:
                response = await client.get(url, timeout=15.0, follow_redirects=False)
                response_time = time.time() - start_time
                status_code = response.status_code
                last_modified = response.headers.get("last-modified")

                if response.status_code in [301, 302, 307, 308]:
                    # Handle Redirect Link mapping
                    redirect_target = self.normalize_url(response.headers.get("Location", ""), url)
                    # Record redirect page
                    db = SessionLocal()
                    try:
                        db_page = db.query(Page).filter(Page.website_id == self.website_id, Page.url == url).first()
                        if not db_page:
                            db_page = Page(website_id=self.website_id, url=url)
                            db.add(db_page)
                        db_page.status_code = status_code
                        db_page.canonical_url = redirect_target
                        db_page.is_indexable = False
                        db_page.response_time = response_time
                        db_page.last_crawled_at = datetime.utcnow()
                        db.commit()
                    except Exception as e:
                        logger.error(f"Error saving redirect page {url}: {e}")
                    finally:
                        db.close()

                    # Queue the redirect target
                    async with self.lock:
                        if redirect_target not in self.queued_urls and self.is_internal(redirect_target):
                            self.queued_urls.add(redirect_target)
                            await self.url_queue.put((redirect_target, depth + 1))

                    self.url_queue.task_done()
                    continue

                if "text/html" not in response.headers.get("content-type", "").lower():
                    # Non-HTML pages (like pdf, etc.)
                    db = SessionLocal()
                    try:
                        db_page = db.query(Page).filter(Page.website_id == self.website_id, Page.url == url).first()
                        if not db_page:
                            db_page = Page(website_id=self.website_id, url=url)
                            db.add(db_page)
                        db_page.status_code = status_code
                        db_page.response_time = response_time
                        db_page.last_crawled_at = datetime.utcnow()
                        db.commit()
                    except Exception as e:
                        logger.error(f"Error saving non-HTML page {url}: {e}")
                    finally:
                        db.close()

                    self.url_queue.task_done()
                    continue

                # HTML Parsing
                soup = BeautifulSoup(response.text, "html.parser")

                # Store Page, Images, External Links, Schemas
                db_page = await self.save_page_data(url, status_code, response_time, last_modified, soup)

                # Collect links on the page and separate internal/external
                internal_targets = []
                for a in soup.find_all("a"):
                    href = a.get("href")
                    if href:
                        abs_href = self.normalize_url(href, url)
                        anchor = a.get_text().strip()
                        is_nofollow = "nofollow" in a.get("rel", [])
                        if self.is_internal(abs_href):
                            internal_targets.append({
                                "url": abs_href,
                                "anchor": anchor[:512],
                                "nofollow": is_nofollow,
                            })

                # Save topological internal links mapping
                await self.save_internal_links_relations(db_page.id, internal_targets)

                # Queue newly discovered internal URLs
                async with self.lock:
                    for target in internal_targets:
                        target_url = target["url"]
                        if target_url not in self.queued_urls and target_url not in self.visited_urls:
                            self.queued_urls.add(target_url)
                            await self.url_queue.put((target_url, depth + 1))

            except Exception as e:
                response_time = time.time() - start_time
                logger.error(f"Failed crawling {url}: {e}")
                # Save failed page record
                db = SessionLocal()
                try:
                    db_page = db.query(Page).filter(Page.website_id == self.website_id, Page.url == url).first()
                    if not db_page:
                        db_page = Page(website_id=self.website_id, url=url)
                        db.add(db_page)
                    db_page.status_code = 500
                    db_page.response_time = response_time
                    db_page.last_crawled_at = datetime.utcnow()
                    db.commit()
                except Exception as db_err:
                    logger.error(f"Failed logging page fetch exception to DB: {db_err}")
                finally:
                    db.close()

            # Update live stats of job progress
            pages_remaining = self.url_queue.qsize()
            await self.update_job_status("running", pages_remaining=pages_remaining)

            self.url_queue.task_done()

    async def run(self):
        """Starts the asynchronous concurrent crawl engine."""
        # Check current website record
        db = SessionLocal()
        website = db.query(Website).filter(Website.id == self.website_id).first()
        if not website:
            logger.error(f"Website with ID {self.website_id} not found.")
            await self.update_job_status("failed", error_msg="Website not found in database.")
            db.close()
            return
        db.close()

        await self.update_job_status("running", pages_remaining=1)

        # Setup client
        headers = {"User-Agent": self.user_agent}
        async with httpx.AsyncClient(headers=headers, follow_redirects=False, verify=False) as client:
            # 1. Fetch robots.txt
            await self.fetch_robots_txt(client)
            if self.robots_blocked_homepage:
                await self.update_job_status(
                    "running",
                    warning_msg="robots.txt blocks the crawl of the homepage start URL.",
                )

            # 2. Discover URLs from sitemap
            sitemap_urls = await self.discover_sitemap_urls(client)
            for s_url in sitemap_urls:
                if s_url not in self.queued_urls:
                    self.queued_urls.add(s_url)
                    await self.url_queue.put((s_url, 1))

            # 3. Add seed start_url
            if self.start_url not in self.queued_urls:
                self.queued_urls.add(self.start_url)
                await self.url_queue.put((self.start_url, 1))

            # 4. Start concurrent workers
            workers_count = min(self.concurrency, self.max_pages)
            worker_tasks = []
            for _ in range(workers_count):
                task = asyncio.create_task(self.worker(client))
                worker_tasks.append(task)

            # Wait for queue to be empty
            await self.url_queue.join()

            # Shutdown workers cleanly
            for _ in range(workers_count):
                await self.url_queue.put(None)

            await asyncio.gather(*worker_tasks, return_exceptions=True)

            # 5. Populate inlinks counts for pages
            self.recalculate_internal_inlinks_counts()

        # Final Status Update
        await self.update_job_status("completed", pages_remaining=0)

    def recalculate_internal_inlinks_counts(self):
        """Recalculates the incoming links counts of crawled pages of this website."""
        db = SessionLocal()
        try:
            pages = db.query(Page).filter(Page.website_id == self.website_id).all()
            for page in pages:
                # Count inbound links inside internal_links table
                inbound_count = db.query(InternalLink).filter(InternalLink.target_page_id == page.id).count()
                page.inlinks_count = inbound_count
            db.commit()
        except Exception as e:
            logger.error(f"Error recalculating internal inlinks: {e}")
        finally:
            db.close()
