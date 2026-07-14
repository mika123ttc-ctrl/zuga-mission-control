from typing import List

from sqlalchemy.orm import Session

from backend.models.page import InternalLink, Page, PageImage, SchemaMarkup
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class CrawlIssuesRule(BaseRule):
    """Detects crawler-discovered issues: missing alt text, missing schema, and broken internal links."""

    name = "Crawl Issues Detection"
    category = "Technical SEO"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Fetch indexable pages for this website
        pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(Page.is_indexable)
            .filter(Page.status_code == 200)
            .all()
        )

        for p in pages:
            # 1. Missing Alt Text on Images
            missing_alt_images = (
                session.query(PageImage)
                .filter(PageImage.page_id == p.id)
                .filter((PageImage.alt_text == None) | (PageImage.alt_text == ""))
                .all()
            )
            if missing_alt_images:
                count = len(missing_alt_images)
                impact_level = "Low"
                effort_level = "Easy"
                confidence = 90.0
                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Low",
                )

                title = f"Add missing image alt attributes on {p.url}"
                description = (
                    f"We discovered {count} image(s) on this page that lack alternative text (alt text). "
                    f"Alternative text is vital for search engine image indexing and accessibility for visually impaired users."
                )
                why_it_matters = (
                    f"Why did I get this? Our crawl scan detected that {count} image(s) on {p.url} do not have alt attributes.\n\n"
                    f"Why does it matter? Search engines cannot 'see' images. They rely on alt text to understand what the image represents. "
                    f"Alt attributes also power screen readers, ensuring your fitness platform complies with standard accessibility guidelines.\n\n"
                    f"What happens if I ignore it? You miss out on organic image search rankings, and search engines may penalize the user experience quality of your site.\n\n"
                    f"How do I fix it? Add descriptive alt text to the HTML image elements on this page."
                )
                expected_seo_outcome = "Improved Google Image search visibility and enhanced site-wide accessibility scoring."
                expected_business_outcome = "Higher user satisfaction and complete compliance with digital accessibility laws."

                recommendations.append(
                    RecommendationOutput(
                        title=title,
                        description=description,
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason=f"Page contains {count} image(s) missing alt text tags.",
                        suggested_actions=[
                            "Open the page code or content editor.",
                            "Identify the images and apply unique, context-rich alt text detailing the scene.",
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome=expected_seo_outcome,
                        expected_business_outcome=expected_business_outcome,
                        supporting_data={
                            "url": p.url,
                            "missing_alt_count": count,
                            "images": [img.url for img in missing_alt_images[:10]],
                        },
                    )
                )

            # 2. Missing Schema Markup
            schemas_count = (
                session.query(SchemaMarkup)
                .filter(SchemaMarkup.page_id == p.id)
                .count()
            )
            if schemas_count == 0:
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 80.0
                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                title = f"Implement structured schema markup on {p.url}"
                description = (
                    f"This page does not contain any structured schema markup (JSON-LD). "
                    f"Adding structured schemas like Article, FAQPage, or LocalBusiness helps search engines display rich results."
                )
                why_it_matters = (
                    f"Why did I get this? Our crawl scan did not find any JSON-LD schema tags on {p.url}.\n\n"
                    f"Why does it matter? Schema markup is a machine-readable format that explicitly describes your page's content "
                    f"to search engines. Adding schema unlocks rich search features, such as FAQ accordions or ratings, directly on Google.\n\n"
                    f"What happens if I ignore it? You remain eligible only for standard, plain text search snippets, losing clicks to rich competitor snippets.\n\n"
                    f"How do I fix it? Add valid JSON-LD schema code to the page's HTML template."
                )
                expected_seo_outcome = "Eligibility for rich snippets on search results, which can raise organic click rates."
                expected_business_outcome = "Stronger, more visually outstanding brand presence in search listings."

                recommendations.append(
                    RecommendationOutput(
                        title=title,
                        description=description,
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason="Page does not have any structured JSON-LD schema markup.",
                        suggested_actions=[
                            "Generate a relevant JSON-LD schema matching the page type (e.g. Article, Organization).",
                            "Insert the schema script inside the head section of this page.",
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome=expected_seo_outcome,
                        expected_business_outcome=expected_business_outcome,
                        supporting_data={"url": p.url},
                    )
                )

        # 3. Broken Internal Links (pages containing links pointing to broken internal pages)
        broken_internal_links = (
            session.query(InternalLink)
            .join(Page, InternalLink.target_page_id == Page.id)
            .filter(InternalLink.website_id == website_id)
            .filter(Page.status_code >= 400)
            .all()
        )

        # Group by source page
        source_page_map = {}
        for link in broken_internal_links:
            source_page_map.setdefault(link.source_page_id, []).append(link)

        for source_id, links_list in source_page_map.items():
            source_page = session.query(Page).filter(Page.id == source_id).first()
            if not source_page:
                continue

            count = len(links_list)
            impact_level = "High"
            effort_level = "Easy"
            confidence = 95.0
            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="High",
            )

            title = f"Fix broken internal links on {source_page.url}"
            description = (
                f"We detected {count} broken internal link(s) on this page. "
                f"Visitors and search engine crawlers clicking these links will hit error pages, creating a bad user experience."
            )
            why_it_matters = (
                f"Why did I get this? Our crawl discovered that {source_page.url} links to one or more internal pages returning errors.\n\n"
                f"Why does it matter? Dead links act as roadblocks for users and crawlers alike. It wastes crawl budget and dilutes page authority "
                f"flow across your domain.\n\n"
                f"What happens if I ignore it? Prospective customers hitting error links will immediately leave, and search engines may de-rank your page.\n\n"
                f"How do I fix it? Edit the page content to point to the correct active page URL or remove the broken links."
            )
            expected_seo_outcome = "Seamless crawl navigation pathways and preserved internal page-rank authority distribution."
            expected_business_outcome = "Frictionless site journeys, keeping visitors on-site to register for programs."

            recommendations.append(
                RecommendationOutput(
                    title=title,
                    description=description,
                    category=self.category,
                    priority=roi_score,
                    estimated_impact=self.map_impact(impact_level),
                    difficulty=effort_level,
                    confidence_score=confidence / 100.0,
                    reason=f"Page links internally to {count} non-existent or broken pages.",
                    suggested_actions=[
                        "Locate the broken anchor link in the page body.",
                        "Update the href to point to the correct active destination URL, or remove the link entirely.",
                    ],
                    page_id=source_page.id,
                    roi_score=roi_score,
                    why_it_matters=why_it_matters,
                    expected_seo_outcome=expected_seo_outcome,
                    expected_business_outcome=expected_business_outcome,
                    supporting_data={
                        "url": source_page.url,
                        "broken_links_count": count,
                        "broken_links": [
                            {"target_url": l.target_page.url, "anchor_text": l.anchor_text}
                            for l in links_list[:10]
                        ],
                    },
                )
            )

        return recommendations
