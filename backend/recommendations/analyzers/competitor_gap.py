from typing import List
from sqlalchemy.orm import Session
from backend.models.keyword import WebsiteKeyword, Keyword
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class CompetitorGapAnalyzer(BaseAnalyzer):
    """Analyzes keyword gap rankings relative to industry competitors."""

    category: str = "Competitor Gap"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find keywords with high search volume (> 500) where our website is either not ranking or ranking poorly (> 30)
        poor_rank_keywords = (
            session.query(WebsiteKeyword, Keyword)
            .join(Keyword, WebsiteKeyword.keyword_id == Keyword.id)
            .filter(WebsiteKeyword.website_id == website_id)
            .filter((WebsiteKeyword.ranking == None) | (WebsiteKeyword.ranking > 30))
            .filter(Keyword.search_volume >= 500)
            .all()
        )

        for wk, k in poor_rank_keywords:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=85,
                business_value=85,
                estimated_effort=70,  # Medium/Hard Effort to write new targeted page
                confidence=0.80
            )

            recommendations.append(
                RecommendationOutput(
                    title=f"Target competitor keyword gap: '{k.keyword}'",
                    description=(
                        f"Your competitors are ranking for high-volume keyword '{k.keyword}' "
                        f"(SV: {k.search_volume}), while your site ranks in position {wk.ranking or '30+'}. "
                        f"Creating a dedicated high-quality page will bridge this traffic gap."
                    ),
                    category=self.category,
                    priority=score_details.opportunity_score,
                    estimated_impact=score_details.estimated_impact,
                    difficulty=self.get_difficulty_string(score_details.estimated_effort),
                    confidence_score=score_details.confidence,
                    reason=f"High search volume keyword ({k.search_volume}) with low ranking visibility relative to active competitors.",
                    suggested_actions=[
                        f"Conduct SERP research to examine the structure of competitor content ranking for '{k.keyword}'.",
                        f"Outline a comprehensive content asset targeting '{k.keyword}' with superior depth, formatting, and graphics.",
                        "Publish the page and ensure strong initial internal links from other high-authority pages."
                    ],
                    page_id=None,
                    roi_score=score_details.opportunity_score
                )
            )

        return recommendations
