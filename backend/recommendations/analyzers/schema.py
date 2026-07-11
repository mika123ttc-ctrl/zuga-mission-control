from typing import List
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.models.page import Page, SchemaMarkup
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.schemas import RecommendationOutput


class SchemaAnalyzer(BaseAnalyzer):
    """Analyzes search engine markup schemas for rich result opportunities."""

    category: str = "Schema"

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Rule: No FAQ schema -> Add Structured Data
        # Select pages that don't have SchemaMarkup of type FAQPage or FAQ
        pages = session.query(Page).filter(Page.website_id == website_id).all()

        for p in pages:
            # Check if page has FAQ schema
            has_faq = (
                session.query(func.count(SchemaMarkup.id))
                .filter(SchemaMarkup.page_id == p.id)
                .filter(SchemaMarkup.schema_type.ilike("%FAQ%"))
                .scalar()
            ) > 0

            if not has_faq:
                score_details = self.calculate_opportunity_score(
                    traffic_opportunity=70,
                    business_value=60,
                    estimated_effort=30,  # Easy effort
                    confidence=0.80
                )

                recommendations.append(
                    RecommendationOutput(
                        title=f"Add FAQ structured schema to: {p.url}",
                        description=(
                            f"The page {p.url} is missing FAQ structured data. "
                            f"Adding FAQ schema markup allows search engines to display interactive "
                            f"dropdown questions directly in search results, increasing screen real estate and visibility."
                        ),
                        category=self.category,
                        priority=score_details.opportunity_score,
                        estimated_impact=score_details.estimated_impact,
                        difficulty=self.get_difficulty_string(score_details.estimated_effort),
                        confidence_score=score_details.confidence,
                        reason="No FAQ schema markup detected on page, missing rich snippet eligibility.",
                        suggested_actions=[
                            "Formulate 2-3 common user questions and short answers relevant to this page content.",
                            "Format the Q&As using Schema.org FAQPage JSON-LD syntax.",
                            "Inject the generated JSON-LD script into the page's HTML or via CMS schema controls."
                        ],
                        page_id=p.id,
                        roi_score=score_details.opportunity_score
                    )
                )

        return recommendations
