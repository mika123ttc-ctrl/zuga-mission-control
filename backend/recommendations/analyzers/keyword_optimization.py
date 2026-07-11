from typing import List

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.keyword import Keyword, SERPRanking
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class KeywordOptimizationAnalyzer(BaseAnalyzer):
    """Analyzes keyword targeting and overlap issues."""

    category: str = "Keyword Optimization"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule: Keyword cannibalization detected -> Merge/Optimize Pages
        cannibalized_keywords = (
            session.query(
                SERPRanking.keyword_id,
                func.count(func.distinct(SERPRanking.url)).label("url_count"),
            )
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
                confidence=0.85,
            )

            desc = (
                f"Multiple pages ({', '.join(url_list[:3])}) are "
                f"ranking/competing for the exact same keyword '{k.keyword}'. "
                "Keyword cannibalization splits link equity and confuses search "
                "engines on which page to prioritize."
            )

            reason_text = (
                f"Detected {url_count} different URLs ranking on Google for "
                f"'{k.keyword}' simultaneously."
            )

            suggested_actions = [
                "Choose one high-authority 'master' page as the main target.",
                "Consolidate thin/overlapping content into the master page.",
                "Set up 301 redirects or canonical tags if necessary.",
            ]

            recommendations.append(
                RecommendationOutput(
                    title=f"Resolve keyword cannibalization for keyword '{k.keyword}'",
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
                    page_id=None,
                    roi_score=score_details.opportunity_score,
                )
            )

        return recommendations
