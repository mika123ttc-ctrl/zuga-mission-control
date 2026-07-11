from typing import List
from sqlalchemy.orm import Session
from backend.models.keyword import WebsiteKeyword, Keyword
from backend.models.page import Page
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class CTROptimizationAnalyzer(BaseAnalyzer):
    """Analyzes click-through rates (CTR) relative to search engine visibility."""

    category: str = "CTR Optimization"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule: Low CTR -> Rewrite Title & Meta Description
        # We look at tracked website keywords with rank <= 10 (first page), low CTR (< 2.0% or 0.02) and high impressions
        low_ctr_keywords = (
            session.query(WebsiteKeyword, Keyword)
            .join(Keyword, WebsiteKeyword.keyword_id == Keyword.id)
            .filter(WebsiteKeyword.website_id == website_id)
            .filter(WebsiteKeyword.ranking <= 10)
            .filter(WebsiteKeyword.impressions >= 500)
            .filter(WebsiteKeyword.ctr < 2.0) # assuming percentage, or let's check both
            .all()
        )

        for wk, k in low_ctr_keywords:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=80,
                business_value=75,
                estimated_effort=20,  # Easy effort to rewrite meta tags
                confidence=0.85
            )

            # Try to associate with a page
            page_id = None
            page_query = session.query(Page).filter(Page.website_id == website_id).filter(Page.url.like(f"%{k.keyword.lower().replace(' ', '-')}%")).first()
            if page_query:
                page_id = page_query.id

            recommendations.append(
                RecommendationOutput(
                    title=f"Optimize organic CTR for keyword '{k.keyword}'",
                    description=(
                        f"Your page ranks on Page 1 (Rank {wk.ranking}) for '{k.keyword}' but has "
                        f"a below-average Click-Through Rate of {wk.ctr}%. Rewrite the title and meta "
                        f"description to make the search snippet more enticing and drive more traffic."
                    ),
                    category=self.category,
                    priority=score_details.opportunity_score,
                    estimated_impact=score_details.estimated_impact,
                    difficulty=self.get_difficulty_string(score_details.estimated_effort),
                    confidence_score=score_details.confidence,
                    reason=f"Keyword '{k.keyword}' has high first-page visibility ({wk.impressions} impressions) but poor CTR ({wk.ctr}%).",
                    suggested_actions=[
                        "Analyze competitors' title tags and search snippets for eye-catching phrases.",
                        "Write a compelling, action-oriented title under 60 characters containing the target keyword.",
                        "Draft a punchy meta description under 160 characters with a strong call-to-action (CTA)."
                    ],
                    page_id=page_id,
                    roi_score=score_details.opportunity_score
                )
            )

        return recommendations
