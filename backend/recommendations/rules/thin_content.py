from typing import List

from sqlalchemy.orm import Session

from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class ThinContentRule(BaseRule):
    """Detects pages with word count below 500 and recommends content expansion."""

    name = "Thin Content"
    category = "Content"

    def __init__(self, threshold: int = 500, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.threshold = threshold

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find indexable pages with non-zero word count below threshold
        pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(Page.is_indexable)
            .filter(Page.status_code == 200)
            .filter(Page.word_count > 0)
            .filter(Page.word_count < self.threshold)
            .all()
        )

        for p in pages:
            impact_level = "Medium"
            effort_level = "Medium"
            confidence = 80.0

            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="Medium",
            )

            title = f"Expand shallow content on {p.url} to satisfy searchers"
            description = (
                f"This page contains only {p.word_count} words of text. Search engines classify short, "
                f"shallow pages as low value, which prevents them from ranking well."
            )
            why_it_matters = (
                f"Why did I get this? Our crawl scan detected that {p.url} contains only {p.word_count} words, "
                f"falling below the quality guideline of {self.threshold} words.\n\n"
                f"Why does it matter? Search algorithms prioritize in-depth, expert content that thoroughly "
                f"answers searcher questions. Short pages often lack the semantic richness to compete for high-value terms.\n\n"
                f"What happens if I ignore it? The page will continue to struggle for visibility, and you miss out on "
                f"valuable organic class registrations and web inquiries.\n\n"
                f"How do I fix it? Expand the content by adding helpful sections, detailed benefits, instructor insights, and answering user FAQs."
            )
            expected_seo_outcome = "Substantial boost in indexing quality, organic visibility, and keyword rank opportunities."
            expected_business_outcome = "Increased visitor engagement, longer reading times, and greater trust, driving higher qualified class sign-ups."

            suggested_actions = [
                "Audit the top-ranking competitor pages to see what subtopics, guides, or details they cover.",
                "Enrich your article with practical details, local training options, or step-by-step fitness routines.",
                "Incorporate a structured FAQ section answering the most common questions related to your class topic.",
            ]

            recommendations.append(
                RecommendationOutput(
                    title=title,
                    description=description,
                    category=self.category,
                    priority=roi_score,
                    estimated_impact=self.map_impact(impact_level),
                    difficulty=effort_level,
                    confidence_score=confidence / 100.0,
                    reason=f"Page copy length ({p.word_count} words) is below our recommended minimum quality baseline of {self.threshold} words.",
                    suggested_actions=suggested_actions,
                    page_id=p.id,
                    roi_score=roi_score,
                    why_it_matters=why_it_matters,
                    expected_seo_outcome=expected_seo_outcome,
                    expected_business_outcome=expected_business_outcome,
                    supporting_data={
                        "url": p.url,
                        "word_count": p.word_count,
                        "threshold": self.threshold,
                    },
                )
            )

        return recommendations
