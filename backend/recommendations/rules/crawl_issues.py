from collections import defaultdict
from typing import List
from urllib.parse import urlparse

from sqlalchemy.orm import Session

from backend.models.page import InternalLink, Page, SchemaMarkup
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class CrawlIssuesRule(BaseRule):
    """Detects missing image alt texts, missing schema markup, broken internal links, and orphan pages from crawls."""

    name = "Crawl Issues"
    category = "Technical SEO"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Fetch indexable pages
        pages = session.query(Page).filter(Page.website_id == website_id).all()

        active_pages = [p for p in pages if p.is_indexable and p.status_code == 200]
        page_by_id = {p.id: p for p in pages}

        # 1. Detect Broken Internal Links
        internal_links = (
            session.query(InternalLink)
            .filter(InternalLink.website_id == website_id)
            .all()
        )

        broken_by_source = defaultdict(list)
        for link in internal_links:
            source_page = page_by_id.get(link.source_page_id)
            target_page = page_by_id.get(link.target_page_id)

            if source_page and target_page:
                if target_page.status_code and target_page.status_code >= 400:
                    broken_by_source[source_page].append(
                        {
                            "target_url": target_page.url,
                            "status_code": target_page.status_code,
                            "anchor_text": link.anchor_text or "",
                        }
                    )

        for src_page, dead_links in broken_by_source.items():
            impact_level = "High"
            effort_level = "Easy"
            confidence = 95.0

            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="High",
            )

            dead_urls_str = ", ".join([dl["target_url"] for dl in dead_links[:3]])
            title = f"Repair broken internal links on {src_page.url}"
            description = (
                f"We detected {len(dead_links)} broken internal link(s) on this page pointing to: {dead_urls_str}. "
                f"Broken links waste search engine crawl efficiency and result in dead ends for users."
            )
            why_it_matters = (
                f"Why did I get this? Our crawl scan hit {src_page.url} and detected links pointing to URLs that returned dead/error status codes.\n\n"
                f"Why does it matter? Broken links are toxic to both search rankings and user retention. Google flags websites with frequent broken links as abandoned or poor quality, reducing their crawl priority. Users encountering dead ends will bounce instantly.\n\n"
                f"What happens if I ignore it? Wasted crawl budget, lowered organic rankings, and lost conversions as users leave your site.\n\n"
                f"How do I fix it? Edit the page content to update the links to correct active URLs or remove the links entirely."
            )

            recommendations.append(
                RecommendationOutput(
                    title=title,
                    description=description,
                    category=self.category,
                    priority=roi_score,
                    estimated_impact=self.map_impact(impact_level),
                    difficulty=effort_level,
                    confidence_score=confidence / 100.0,
                    reason=f"Found {len(dead_links)} internal link(s) pointing to non-existent or broken pages.",
                    suggested_actions=[
                        "Locate the link element on the page content.",
                        "Update the link URL to point directly to an active, valid page.",
                        "If the target page is deleted, remove the link markup or redirect the target page.",
                    ],
                    page_id=src_page.id,
                    roi_score=roi_score,
                    why_it_matters=why_it_matters,
                    expected_seo_outcome="Lowered bounce rate, recovered search authority flow, and optimal crawl budget usage.",
                    expected_business_outcome="Continuous, uninterrupted visitor navigation paths leading to higher conversions.",
                    supporting_data={"url": src_page.url, "broken_links": dead_links},
                )
            )

        # 2. Detect Orphan Pages
        for p in active_pages:
            # Check if this page is not the homepage (e.g. path is not "/" or "")
            parsed_url = urlparse(p.url)
            path = parsed_url.path.strip("/")
            if not path:
                continue  # skip homepage

            if p.inlinks_count == 0:
                impact_level = "High"
                effort_level = "Easy"
                confidence = 90.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                recommendations.append(
                    RecommendationOutput(
                        title=f"Connect orphaned indexable page: {p.url}",
                        description=(
                            "This page has 0 incoming internal links. "
                            "Orphan pages are highly isolated, meaning search crawlers and users cannot "
                            "reach them through standard navigation pathways."
                        ),
                        category="Internal Linking",
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason="Page is indexable but has zero incoming internal links pointing to it.",
                        suggested_actions=[
                            "Add contextual internal links pointing to this page from high-authority live pages.",
                            "Include this URL in your main navigation or site sitemap if highly critical.",
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=(
                            f"Why did I get this? {p.url} is an orphan page with no incoming internal links.\n\n"
                            f"Why does it matter? Search engine crawlers navigate websites by following links. If a page has no internal incoming links, Google's crawler may never discover or re-crawl it, rendering its organic search visibility near-zero.\n\n"
                            f"What happens if I ignore it? The content remains hidden, yielding zero organic traffic or utility.\n\n"
                            f"How do I fix it? Link contextually to this page from relevant posts."
                        ),
                        expected_seo_outcome="Full search indexation discovery and distribution of organic authority.",
                        expected_business_outcome="Increased search reach and signups for the orphaned training or program offerings.",
                        supporting_data={"url": p.url},
                    )
                )

        # 3. Detect Missing Alt Text
        for p in active_pages:
            if p.images_data:
                # Find images with missing alt text
                missing_alt_images = []
                for img in p.images_data:
                    alt = img.get("alt")
                    if alt is None or not str(alt).strip():
                        missing_alt_images.append(img.get("url"))

                if missing_alt_images:
                    impact_level = "Medium"
                    effort_level = "Easy"
                    confidence = 80.0

                    roi_score = self.calculate_priority_score(
                        impact_rating=impact_level,
                        effort_rating=effort_level,
                        confidence_percent=confidence,
                        business_value_rating="Medium",
                    )

                    recommendations.append(
                        RecommendationOutput(
                            title=f"Add missing image alt text on {p.url}",
                            description=(
                                f"We found {len(missing_alt_images)} image(s) on this page missing alternative text. "
                                f"Alt text describes images for screen readers and is parsed by search engine crawlers."
                            ),
                            category=self.category,
                            priority=roi_score,
                            estimated_impact=self.map_impact(impact_level),
                            difficulty=effort_level,
                            confidence_score=confidence / 100.0,
                            reason=f"Found {len(missing_alt_images)} image asset(s) with missing or empty alt text attributes.",
                            suggested_actions=[
                                "Locate the affected image tag inside the HTML.",
                                "Insert a descriptive, concise alt attribute explaining what the image displays (e.g., 'yoga warrior pose trainer').",
                            ],
                            page_id=p.id,
                            roi_score=roi_score,
                            why_it_matters=(
                                f"Why did I get this? Image assets on {p.url} are missing alt tags.\n\n"
                                f"Why does it matter? Alt tags are key search cues. They provide critical context to search bots (who cannot 'see' images) and are required to comply with WCAG accessibility guidelines. Adding descriptive alt tags unlocks Google Image Search traffic.\n\n"
                                f"What happens if I ignore it? Reduced rankings, missed image searches, and potential accessibility complaints.\n\n"
                                f"How do I fix it? Inject descriptive 'alt' attribute text."
                            ),
                            expected_seo_outcome="Better organic visibility and indexation in image-specific search results.",
                            expected_business_outcome="Improved web compliance and a boost in referral visitors from image results.",
                            supporting_data={
                                "url": p.url,
                                "missing_alt_count": len(missing_alt_images),
                                "affected_images": missing_alt_images[:5],
                            },
                        )
                    )

        # 4. Detect Missing Schema Markup
        for p in active_pages:
            # Check if this page has an associated SchemaMarkup record
            schema_exists = (
                session.query(SchemaMarkup).filter(SchemaMarkup.page_id == p.id).first()
                is not None
            )
            if not schema_exists:
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 85.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                recommendations.append(
                    RecommendationOutput(
                        title=f"Implement schema markup on {p.url}",
                        description=(
                            "This page lacks structured JSON-LD schema markup. "
                            "Schema markup provides unambiguous semantic metadata directly to search engine crawlers."
                        ),
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason="Page does not contain any application/ld+json script structured data elements.",
                        suggested_actions=[
                            "Select the relevant Schema type for this page (e.g., Article, Course, FAQ, Event).",
                            "Generate and inject a standard JSON-LD script block inside the head section of the page's HTML.",
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=(
                            f"Why did I get this? Our crawl scan did not detect any JSON-LD structured data on {p.url}.\n\n"
                            f"Why does it matter? Schema markup is how we speak Google's language. By declaring structured metadata, we unlock organic Search Rich Snippets (stars, reviews, event times, FAQ accordions) which dramatically increases organic click-through rates.\n\n"
                            f"What happens if I ignore it? Standard raw search results only, reducing your relative click share compared to schema-rich competitors.\n\n"
                            f"How do I fix it? Create and add a relevant JSON-LD structured script."
                        ),
                        expected_seo_outcome="Eligibility for rich search features and higher organic click-through rates.",
                        expected_business_outcome="Greater trust and brand visibility in organic searches, leading to more conversions.",
                        supporting_data={"url": p.url},
                    )
                )

        return recommendations
