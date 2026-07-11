from typing import List
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.models.keyword import SERPRanking, Keyword
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class KeywordOptimizationAnalyzer(BaseAnalyzer):
    """Analyzes keyword targeting and identifies overlap or cannibalization issues."""

    category: str = "Keyword Optimization"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule: Keyword cannibalization detected -> Merge/Optimize Pages
        # Group SERPRanking by keyword_id and find cases with more than 1 distinct URL
        cannibalized_keywords = (
            session.query(SERPRanking.keyword_id, func.count(func.distinct(SERPRanking.url)).label("url_count"))
            .filter(SERPRanking.website_id == website_id)
            .group_by(SERPRanking.keyword_id)
            .having(func.count(func.distinct(SERPRanking.url)) > 1)
            .all()
        )

        for kw_id, url_count in cannibalized_keywords:
            k = session.query(Keyword).filter(Keyword.id == kw_id).first()
            if not k:
                continue

            # Find all unique URLs ranking for this keyword
            urls = (
                session.query(SERPRanking.url)
                .filter(SERPRanking.website_id == website_id)
                .filter(SERPRanking.keyword_id == kw_id)
                .distinct()
                .all()
            )
            url_list = [u[0] for u in urls if u[0]]

            score_details = self.calculate_opportunity_score(
                traffic_opportunity=80,
                business_value=75,
                estimated_effort=60,  # Harder effort (Medium/Hard)
                confidence=0.85
            )

            recommendations.append(
                RecommendationOutput(
                    title=f"Resolve keyword cannibalization for keyword '{k.keyword}'",
                    description=(
                        f"Multiple pages ({', '.join(url_list[:3])}) are ranking/competing for "
                        f"the exact same keyword '{k.keyword}'. Keyword cannibalization splits link equity "
                        f"and confuses search engines on which page to prioritize."
                    ),
                    category=self.category,
                    priority=score_details.opportunity_score,
                    estimated_impact=score_details.estimated_impact,
                    difficulty=self.get_difficulty_string(score_details.estimated_effort),
                    confidence_score=score_details.confidence,
                    reason=f"Detected {url_count} different URLs ranking on Google for '{k.keyword}' simultaneously.",
                    suggested_actions=[
                        "Choose one high-authority 'master' page to be the main ranking target.",
                        "Consolidate thin/overlapping content from the weaker pages into the master page.",
                        "Set up 301 redirects from the weaker pages to the master, or use canonical tags if keeping both is necessary."
                    ],
                    page_id=None,
                    roi_score=score_details.opportunity_score
                )
            )

        return recommendations
