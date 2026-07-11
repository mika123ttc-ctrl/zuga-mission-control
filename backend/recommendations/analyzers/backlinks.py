from typing import List
from sqlalchemy.orm import Session
from backend.models.backlink import BacklinkOpportunity
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class BacklinkAnalyzer(BaseAnalyzer):
    """Analyzes backlink profiles and high-authority outreach opportunities."""

    category: str = "Backlinks"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find active backlink opportunities
        opps = (
            session.query(BacklinkOpportunity)
            .filter(BacklinkOpportunity.website_id == website_id)
            .filter(BacklinkOpportunity.status == "OPPORTUNITY")
            .all()
        )

        for opp in opps:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=75,
                business_value=80,
                estimated_effort=50,  # Medium Effort
                confidence=0.75
            )

            recommendations.append(
                RecommendationOutput(
                    title=f"Pitch backlink outreach target: {opp.source_domain}",
                    description=(
                        f"Acquire a high-value backlink from '{opp.source_domain}' (DA: {opp.domain_authority}). "
                        f"Their page at '{opp.source_url}' discusses related fitness/yoga concepts and would benefit "
                        f"from linking to your resources."
                    ),
                    category=self.category,
                    priority=score_details.opportunity_score,
                    estimated_impact=score_details.estimated_impact,
                    difficulty=self.get_difficulty_string(score_details.estimated_effort),
                    confidence_score=score_details.confidence,
                    reason=f"High authority domain ({opp.source_domain}) found with contextually relevant linkage potential.",
                    suggested_actions=[
                        f"Draft a personalized outreach email to {opp.contact_email or 'the site editor'}.",
                        f"Suggest adding a link to your target resource page using anchor text '{opp.anchor_text_suggestion or 'Zuga Fitness'}'.",
                        "Offer a brief content exchange or value addition in return for the reference."
                    ],
                    page_id=opp.target_page_suggestion_id,
                    roi_score=score_details.opportunity_score
                )
            )

        return recommendations
