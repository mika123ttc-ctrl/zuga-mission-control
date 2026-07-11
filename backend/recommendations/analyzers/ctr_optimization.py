from typing import List

from sqlalchemy.orm import Session

from backend.models.keyword import Keyword, WebsiteKeyword
from backend.models.page import Page
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class CTROptimizationAnalyzer(BaseAnalyzer):
    """Analyzes click-through rates (CTR) relative to search visibility."""

    category: str = "CTR Optimization"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule: Low CTR -> Rewrite Title & Meta Description
        low_ctr_keywords = (
            session.query(WebsiteKeyword, Keyword)
            .join(Keyword, WebsiteKeyword.keyword_id == Keyword.id)
            .filter(WebsiteKeyword.website_id == website_id)
            .filter(WebsiteKeyword.ranking <= 10)
            .filter(WebsiteKeyword.impressions >= 500)
            .filter(WebsiteKeyword.ctr < 2.0)
            .all()
        )

        for wk, k in low_ctr_keywords:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=80,
                business_value=75,
                estimated_effort=20,  # Easy effort to rewrite meta tags
                confidence=0.85,
            )

            # Try to associate with a page
            page_id = None
            keyword_slug = k.keyword.lower().replace(' ', '-')
            page_query = (
                session.query(Page)
                .filter(Page.website_id == website_id)
                .filter(Page.url.like(f"%{keyword_slug}%"))
                .first()
            )
            if page_query:
                page_id = page_query.id

            desc = (
                f"Your page ranks on Page 1 (Rank {wk.ranking}) for '{k.keyword}' "
                f"but has a below-average CTR of {wk.ctr}%. Rewrite the title and "
                "meta description to make the snippet more enticing."
            )

            reason_text = (
                f"Keyword '{k.keyword}' has high visibility ({wk.impressions} "
                f"impressions) but poor CTR ({wk.ctr}%)."
            )

            suggested_actions = [
                "Analyze competitors' title tags and snippets.",
                "Write a compelling, action-oriented title under 60 characters.",
                "Draft a punchy meta description under 160 characters with CTA.",
            ]

            recommendations.append(
                RecommendationOutput(
                    title=f"Optimize organic CTR for keyword '{k.keyword}'",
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
                    page_id=page_id,
                    roi_score=score_details.opportunity_score,
                )
            )

        return recommendations
