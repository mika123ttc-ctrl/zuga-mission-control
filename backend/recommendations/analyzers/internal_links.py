from typing import List

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.page import InternalLink, Page
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class InternalLinkAnalyzer(BaseAnalyzer):
    """Analyzes page discovery and crawl depth based on internal linking structures."""

    category: str = "Internal Linking"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find count of incoming internal links for each page
        pages = session.query(Page).filter(Page.website_id == website_id).all()

        for p in pages:
            incoming_count = (
                session.query(func.count(InternalLink.id))
                .filter(InternalLink.target_page_id == p.id)
                .scalar()
            )

            if incoming_count < 3:
                score_details = self.calculate_opportunity_score(
                    traffic_opportunity=75,
                    business_value=70,
                    estimated_effort=25,  # Easy Effort
                    confidence=0.85,
                )

                desc = (
                    f"The page {p.url} has only {incoming_count} incoming "
                    "internal links pointing to it. Pages with fewer than 3 "
                    "internal links risk being missed by search crawlers and "
                    "rank poorly because of low authority flow."
                )

                reason_text = (
                    f"Page has only {incoming_count} incoming links, "
                    "restricting crawl authority."
                )

                suggested_actions = [
                    "Identify relevant contextual articles on your site "
                    "discussing related fitness or yoga topics.",
                    f"Add 2-3 links pointing to {p.url} from those established "
                    "posts using descriptive anchor text.",
                    "Ensure anchor texts are natural and use relevant "
                    "variations of target keywords.",
                ]

                recommendations.append(
                    RecommendationOutput(
                        title=f"Add internal links to orphan or low-link page: {p.url}",
                        description=desc,
                        category=self.category,
                        priority=score_details.opportunity_score,
                        estimated_impact=score_details.estimated_impact,
                        difficulty=self.get_difficulty_string(
                            score_details.estimated_effort
                        ),
                        confidence_score=score_details.confidence,
                        reason=reason_text,
                        suggested_actions=suggested_actions,
                        page_id=p.id,
                        roi_score=score_details.opportunity_score,
                    )
                )

        return recommendations
