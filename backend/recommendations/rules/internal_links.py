from typing import List

from sqlalchemy.orm import Session

from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class InternalLinksRule(BaseRule):
    """Detects pages with fewer than 3 incoming internal links and recommends linkage enhancements."""

    name = "Internal Linking"
    category = "Internal Linking"

    def __init__(self, threshold: int = 3, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.threshold = threshold

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find 200 indexable pages with inlinks_count below threshold
        pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(Page.is_indexable)
            .filter(Page.status_code == 200)
            .filter(Page.inlinks_count < self.threshold)
            .all()
        )

        for p in pages:
            impact_level = "Medium"
            effort_level = "Easy"
            confidence = 85.0

            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="Medium",
            )

            title = f"Guide search engine crawlers to isolated page: {p.url}"
            description = (
                f"This page has only {p.inlinks_count} incoming internal links pointing to it. "
                f"Isolated, poorly-linked pages are ignored by search engine crawlers and struggle to rank."
            )
            why_it_matters = (
                f"Why did I get this? Our crawl scan detected that {p.url} is mostly isolated on your site, "
                f"receiving only {p.inlinks_count} internal pathways.\n\n"
                f"Why does it matter? Internal links act like roads for Google's crawlers and your visitors. "
                f"They distribute 'authority flow' throughout your site. Isolated pages receive no authority, "
                f"meaning they stay invisible in search rankings.\n\n"
                f"What happens if I ignore it? The page will remain undiscovered by search crawlers, "
                f"nullifying the effort you put into writing it.\n\n"
                f"How do I fix it? Link to this page contextually from other highly popular posts or class landing pages."
            )
            expected_seo_outcome = "Improved site crawl efficiency, faster indexing of page updates, and a boost in page-specific search authority."
            expected_business_outcome = "Seamless navigation pathways, helping potential fitness students easily discover your specialized guides and class sign-ups."

            suggested_actions = [
                "Identify 2-3 popular, high-traffic articles on your site that cover related fitness or yoga topics.",
                "Insert natural, contextual links in those articles pointing directly to this page.",
                "Use descriptive, keyword-rich anchor text for the link (e.g. 'certified yoga training program') rather than generic words like 'click here'.",
            ]

            recommendations.append(
                RecommendationOutput(
                    title=title,
                    description=description,
                    category=self.category,
                    priority=roi_score,
                    estimated_impact=self.map_impact(impact_level),
                    difficulty=effort_level,
                    confidence_score=confidence / 100.0,
                    reason=f"Page has only {p.inlinks_count} incoming internal links, which falls below our minimum threshold of {self.threshold}.",
                    suggested_actions=suggested_actions,
                    page_id=p.id,
                    roi_score=roi_score,
                    why_it_matters=why_it_matters,
                    expected_seo_outcome=expected_seo_outcome,
                    expected_business_outcome=expected_business_outcome,
                    supporting_data={
                        "url": p.url,
                        "inlinks": p.inlinks_count,
                        "threshold": self.threshold,
                    },
                )
            )

        return recommendations
