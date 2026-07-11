from datetime import datetime, timedelta
from typing import List

from sqlalchemy.orm import Session

from backend.models.keyword import Keyword, WebsiteKeyword
from backend.models.page import Page
from backend.models.recommendation import Article
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class ContentAnalyzer(BaseAnalyzer):
    """Analyzes content freshness and ranking position opportunities."""

    category: str = "Content"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule 1: Position 8-20 with high impressions -> Update Content
        # We look at tracked website keywords with rank 8 to 20 and impressions >= 1000
        keywords_opp = (
            session.query(WebsiteKeyword, Keyword)
            .join(Keyword, WebsiteKeyword.keyword_id == Keyword.id)
            .filter(WebsiteKeyword.website_id == website_id)
            .filter(WebsiteKeyword.ranking >= 8)
            .filter(WebsiteKeyword.ranking <= 20)
            .filter(WebsiteKeyword.impressions >= 1000)
            .all()
        )

        for wk, k in keywords_opp:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=85,
                business_value=80,
                estimated_effort=40,  # Medium Effort
                confidence=0.85,
            )

            # Let's see if we can find a page associated with this keyword
            page_id = None
            keyword_slug = k.keyword.lower().replace(" ", "-")
            page_query = (
                session.query(Page)
                .filter(Page.website_id == website_id)
                .filter(Page.url.like(f"%{keyword_slug}%"))
                .first()
            )
            if page_query:
                page_id = page_query.id

            desc = (
                f"Your website ranks at position {wk.ranking} for '{k.keyword}' "
                f"with a high impression count of {wk.impressions}. Modest content "
                "improvements can push this page to the first page of Google, "
                "dramatically increasing clicks."
            )

            reason_text = (
                f"Keyword '{k.keyword}' is on the cusp of Page 1 "
                f"(Rank {wk.ranking}) with a high impression rate ({wk.impressions})."
            )

            suggested_actions = [
                f"Audit top-3 competitor pages ranking for '{k.keyword}'.",
                "Incorporate highly relevant subtopics, variations, and user FAQs.",
                "Improve keyword usage naturally within headers and early body text.",
            ]

            recommendations.append(
                RecommendationOutput(
                    title=f"Optimize content to push keyword '{k.keyword}' onto Page 1",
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

        # Rule 2: Article/Page older than 12 months -> Refresh Content
        twelve_months_ago = datetime.utcnow() - timedelta(days=365)

        # Check Articles
        old_articles = (
            session.query(Article)
            .filter(Article.website_id == website_id)
            .filter(Article.updated_at < twelve_months_ago)
            .all()
        )

        for art in old_articles:
            score_details = self.calculate_opportunity_score(
                traffic_opportunity=65,
                business_value=60,
                estimated_effort=30,  # Easy/Medium Effort
                confidence=0.80,
            )

            desc = (
                f"The article '{art.title}' has not been updated in over "
                "12 months. Search engines and users favor fresh content."
            )

            reason_text = (
                "Content is older than 12 months and likely has declining ranking "
                "momentum due to freshness factors."
            )

            suggested_actions = [
                "Update outdated statistics, screenshots, references, or dates.",
                "Add a paragraph summarizing recent industry developments or trends.",
                "Republish with a modern date and request re-indexing.",
            ]

            recommendations.append(
                RecommendationOutput(
                    title=f"Refresh outdated article: '{art.title}'",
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
