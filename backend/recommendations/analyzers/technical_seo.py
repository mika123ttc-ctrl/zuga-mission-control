from typing import List

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from backend.models.page import Page
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class TechnicalSEOAnalyzer(BaseAnalyzer):
    """Analyzes pages for missing metadata, headers, or other technical elements."""

    category: str = "Technical SEO"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule 1: Missing H1 -> Technical SEO
        missing_h1_pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(or_(Page.h1_header.is_(None), func.trim(Page.h1_header) == ""))
            .all()
        )

        for p in missing_h1_pages:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=70,
                business_value=65,
                estimated_effort=15,  # Very Easy Effort
                confidence=0.90,
            )

            desc = (
                f"The page at {p.url} has no H1 header. The H1 header is the "
                "most critical on-page SEO element used by search crawlers "
                "to understand page structure."
            )

            recommendations.append(
                RecommendationOutput(
                    title=f"Add missing H1 header to: {p.url}",
                    description=desc,
                    category=self.category,
                    priority=score_details.opportunity_score,
                    estimated_impact=score_details.estimated_impact,
                    difficulty=self.get_difficulty_string(
                        score_details.estimated_effort
                    ),
                    confidence_score=score_details.confidence,
                    reason="H1 header is missing, impairing ranking signals.",
                    suggested_actions=[
                        "Identify the primary topic or search term of this page.",
                        f"Add a single, clear, optimized H1 tag at the top of {p.url}.",
                        "Verify that there is exactly one H1 tag on the page.",
                    ],
                    page_id=p.id,
                    roi_score=score_details.opportunity_score,
                )
            )

        # Rule 2: Missing Meta Description -> Technical SEO
        missing_desc_pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(
                or_(
                    Page.meta_description.is_(None),
                    func.trim(Page.meta_description) == "",
                )
            )
            .all()
        )

        for p in missing_desc_pages:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=60,
                business_value=55,
                estimated_effort=15,  # Very Easy Effort
                confidence=0.85,
            )

            desc = (
                f"The page at {p.url} does not have a meta description. "
                "Search engines may display random snippet text instead, "
                "which lowers search click-through rate."
            )

            recommendations.append(
                RecommendationOutput(
                    title=f"Add missing meta description on: {p.url}",
                    description=desc,
                    category=self.category,
                    priority=score_details.opportunity_score,
                    estimated_impact=score_details.estimated_impact,
                    difficulty=self.get_difficulty_string(
                        score_details.estimated_effort
                    ),
                    confidence_score=score_details.confidence,
                    reason="Meta description is missing.",
                    suggested_actions=[
                        "Write a compelling summary of the page under 160 characters.",
                        "Include the page's primary target keyword and CTA.",
                        "Add the meta description tag to the HTML head of the page.",
                    ],
                    page_id=p.id,
                    roi_score=score_details.opportunity_score,
                )
            )

        return recommendations
