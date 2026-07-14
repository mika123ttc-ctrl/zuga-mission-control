from typing import List

from sqlalchemy.orm import Session

from backend.models.keyword import Keyword, WebsiteKeyword
from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class LowCTRRule(BaseRule):
    """Detects pages with click-through rates below dynamic benchmarks for their ranking position."""

    name = "CTR Opportunities"
    category = "CTR Optimization"

    def get_expected_ctr(self, position: float) -> float:
        """Dynamic expected CTR curve."""
        if position <= 1.5:
            return 25.0
        elif position <= 2.5:
            return 15.0
        elif position <= 3.5:
            return 10.0
        elif position <= 4.5:
            return 7.0
        elif position <= 5.5:
            return 5.0
        elif position <= 10.5:
            return 2.0
        else:
            return 1.0

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find keywords with high impressions on Page 1 but low CTR
        keywords_opp = (
            session.query(WebsiteKeyword, Keyword)
            .join(Keyword, WebsiteKeyword.keyword_id == Keyword.id)
            .filter(WebsiteKeyword.website_id == website_id)
            .filter(WebsiteKeyword.impressions >= 100)
            .all()
        )

        for wk, k in keywords_opp:
            expected_ctr = self.get_expected_ctr(wk.ranking)
            if wk.ctr < expected_ctr:
                impact_level = "High"
                effort_level = "Easy"
                confidence = 80.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                # Try to associate page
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

                title = f"Entice more organic clicks for '{k.keyword}' by rewriting title and meta description"
                description = (
                    f"This page is appearing on the first page of Google (position {wk.ranking}) for the search term '{k.keyword}', "
                    f"but fewer people than expected are clicking it (current CTR: {wk.ctr}%, expected benchmark: {expected_ctr}%). "
                    f"Improving the snippet text will capture more organic visitors directly."
                )
                why_it_matters = (
                    f"Why did I get this? Your page ranks highly at position {wk.ranking} with {wk.impressions} impressions, "
                    f"but its organic click-through rate ({wk.ctr}%) falls below standard user engagement benchmarks.\n\n"
                    f"Why does it matter? Ranking high is only half the battle. If your search snippet looks boring or irrelevant, "
                    f"users will skip over it and click on your competitors instead.\n\n"
                    f"What happens if I ignore it? You waste highly valuable top-page search exposure. Furthermore, search engines "
                    f"monitor low user engagement as a signal of irrelevance, which can eventually lower your rank.\n\n"
                    f"How do I fix it? Rewrite the meta title tag and description to make the listing highly engaging, benefit-driven, "
                    f"and include a clear invitation to click."
                )
                expected_seo_outcome = "Organic click-through rate improvement of +1.5% to +5.0%, preserving high ranking positions."
                expected_business_outcome = (
                    f"Estimated monthly increase of {int(wk.impressions * 0.03)} additional organic visitors "
                    f"to your service guides without needing to change your search engine position, maximizing search value."
                )

                suggested_actions = [
                    f"Write an action-oriented title under 60 characters incorporating the phrase '{k.keyword}' and a power benefit (e.g., 'Certified', 'Fast Results').",
                    "Draft an enticing meta description under 160 characters describing exactly what the reader will learn, plus a clear call-to-action.",
                    "Audit competitor titles in search results and make your value proposition stand out.",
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
                        reason=f"Page is appearing on the first page of search results for '{k.keyword}' but user CTR is below dynamic benchmark.",
                        suggested_actions=suggested_actions,
                        page_id=page_id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome=expected_seo_outcome,
                        expected_business_outcome=expected_business_outcome,
                        supporting_data={
                            "keyword": k.keyword,
                            "ranking": wk.ranking,
                            "ctr": wk.ctr,
                            "expected_ctr": expected_ctr,
                            "impressions": wk.impressions,
                        },
                    )
                )

        return recommendations
