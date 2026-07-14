from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session

from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class OutdatedContentRule(BaseRule):
    """Detects pages last modified over 12 months ago and recommends content freshness updates."""

    name = "Outdated Content"
    category = "Content"

    def parse_modified_date(self, modified_str: str) -> Optional[datetime]:
        """Tolerant parsing of common last modified date/time formats from crawls."""
        if not modified_str:
            return None
        # Try YYYY-MM-DD
        for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"]:
            try:
                return datetime.strptime(
                    (
                        modified_str.strip()[:10]
                        if len(fmt) == 10
                        else modified_str.strip()
                    ),
                    fmt,
                )
            except ValueError:
                continue
        return None

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(Page.last_modified.isnot(None))
            .all()
        )

        twelve_months_ago = datetime.utcnow() - timedelta(days=365)

        for p in pages:
            mod_dt = self.parse_modified_date(p.last_modified)
            if not mod_dt:
                continue

            if mod_dt < twelve_months_ago:
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 80.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                title = (
                    f"Refresh outdated content on {p.url} to regain search authority"
                )
                description = (
                    f"This page has not been updated in over 12 months (last modified: {p.last_modified}). "
                    f"Search engines and users heavily favor fresh, up-to-date fitness and health material."
                )
                why_it_matters = (
                    f"Why did I get this? Our scan identified that {p.url} was last modified on {p.last_modified}, "
                    f"which is over a year ago.\n\n"
                    f"Why does it matter? Over time, content decays. Outdated years, broken links, or stale statistics "
                    f"reduce reading times. Google actively demotes decaying pages in favor of modern resources.\n\n"
                    f"What happens if I ignore it? Your organic ranking positions will gradually decline as competitor "
                    f"sites release newer, updated content.\n\n"
                    f"How do I fix it? Review the text, update statistics, add new class times or guides, and request re-indexing."
                )
                expected_seo_outcome = "Triggered re-crawl, freshness rank boost, and protection against search ranking degradation."
                expected_business_outcome = "Higher conversions and reading engagement by presenting up-to-date training options and active forms."

                suggested_actions = [
                    "Update outdated references, class details, or year mentions in the article.",
                    "Enrich the page copy with fresh statistics, new exercises, or modern corporate fitness tips.",
                    "Update the publication date and submit the URL for re-crawl in Google Search Console.",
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
                        reason=f"Page has not been modified in over 12 months (Last Modified: {p.last_modified}).",
                        suggested_actions=suggested_actions,
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome=expected_seo_outcome,
                        expected_business_outcome=expected_business_outcome,
                        supporting_data={
                            "url": p.url,
                            "last_modified": p.last_modified,
                        },
                    )
                )

        return recommendations
