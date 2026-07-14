from typing import List

from sqlalchemy.orm import Session

from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class MissingMetadataRule(BaseRule):
    """Detects missing Title tags, Meta Descriptions, or H1 headlines on active web pages."""

    name = "Missing Metadata"
    category = "Technical SEO"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(Page.is_indexable)
            .filter(Page.status_code == 200)
            .all()
        )

        for p in pages:
            missing = []
            if not p.meta_title:
                missing.append("Meta Title")
            if not p.meta_description:
                missing.append("Meta Description")
            if not p.h1_header:
                missing.append("Main H1 Headline")

            if missing:
                impact_level = (
                    "High"
                    if "Meta Title" in missing or "Main H1 Headline" in missing
                    else "Medium"
                )
                effort_level = "Easy"
                confidence = 90.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="High",
                )

                missing_str = ", ".join(missing)
                title = f"Create missing search text and headline ({missing_str}) on {p.url}"
                description = (
                    f"This page is currently missing essential search text: {missing_str}. "
                    f"Without these elements, search engines struggle to understand your topic, "
                    f"and your site looks broken or empty in search results."
                )
                why_it_matters = (
                    f"Why did I get this? Our crawler scanned {p.url} and found that the following critical search signals are empty: {missing_str}.\n\n"
                    f"Why does it matter? Meta titles and descriptions are your organic billboard on Google. "
                    f"The main H1 headline is the first thing a user and search engine reads on-page to confirm relevance. "
                    f"Leaving them blank blocks your page from ranking well.\n\n"
                    f"What happens if I ignore it? Google will auto-generate random, uninviting snippets for your link, "
                    f"severely suppressing your traffic and click-through rates.\n\n"
                    f"How do I fix it? Set a unique title tag under 60 characters, an action-oriented description under 160 characters, "
                    f"and insert a clear on-page H1 headline."
                )
                expected_seo_outcome = "Optimized, inviting search engine snippets and rapid search engine indexing boosts."
                expected_business_outcome = "Higher user trust and increased organic clicks directly onto your program page."

                suggested_actions = []
                if "Meta Title" in missing:
                    suggested_actions.append(
                        "Draft a unique title under 60 characters showcasing your primary topic benefit."
                    )
                if "Meta Description" in missing:
                    suggested_actions.append(
                        "Write a descriptive summary under 160 characters inviting searchers to visit."
                    )
                if "Main H1 Headline" in missing:
                    suggested_actions.append(
                        "Add a single, prominent H1 headline at the very top of the page's visible text."
                    )

                recommendations.append(
                    RecommendationOutput(
                        title=title,
                        description=description,
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason=f"Page lacks essential SEO tags: {missing_str}.",
                        suggested_actions=suggested_actions,
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome=expected_seo_outcome,
                        expected_business_outcome=expected_business_outcome,
                        supporting_data={"url": p.url, "missing_elements": missing},
                    )
                )

        return recommendations
