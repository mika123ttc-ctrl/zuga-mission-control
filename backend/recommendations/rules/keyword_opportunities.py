from typing import List
from sqlalchemy.orm import Session
from backend.models.keyword import Keyword, WebsiteKeyword
from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class KeywordOpportunitiesRule(BaseRule):
    """Detects pages ranking at positions 8-20 with impressions > 100 and recommends content enhancements."""

    name = "Keyword Opportunities"
    category = "Content"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find keywords ranking between 8 and 20 with impressions > 100
        keywords_opp = (
            session.query(WebsiteKeyword, Keyword)
            .join(Keyword, WebsiteKeyword.keyword_id == Keyword.id)
            .filter(WebsiteKeyword.website_id == website_id)
            .filter(WebsiteKeyword.ranking >= 8)
            .filter(WebsiteKeyword.ranking <= 20)
            .filter(WebsiteKeyword.impressions > 100)
            .all()
        )

        for wk, k in keywords_opp:
            impact_level = "High"
            effort_level = "Medium"
            confidence = 85.0

            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="High"
            )

            # Find page associated with this keyword
            page_id = None
            page_url = None
            keyword_slug = k.keyword.lower().replace(" ", "-")
            page_query = (
                session.query(Page)
                .filter(Page.website_id == website_id)
                .filter(Page.url.like(f"%{keyword_slug}%"))
                .first()
            )
            if page_query:
                page_id = page_query.id
                page_url = page_query.url

            page_label = page_url if page_url else f"landing page for '{k.keyword}'"

            title = f"Enhance page copy to capture first-page searchers for '{k.keyword}'"
            description = (
                f"Your website is appearing on Page 2 of Google (position {wk.ranking}) for the search term '{k.keyword}'. "
                f"Because this term has high visibility ({wk.impressions} impressions), making standard content updates "
                f"can push this page to the first page, dramatically increasing your clicks."
            )
            why_it_matters = (
                f"Why did I get this? Your page ranks at position {wk.ranking} with {wk.impressions} search impressions, "
                f"meaning search engines already find it highly relevant.\n\n"
                f"Why does it matter? Over 90% of searchers never click past the first page. Being on Page 2 means you are missing "
                f"the vast majority of potential traffic.\n\n"
                f"What happens if I ignore it? You continue to rank where almost no one can see you, allowing competitor sites to capture "
                f"all prospective fitness sign-ups.\n\n"
                f"How do I fix it? You need to enrich the page copy to thoroughly satisfy user search intent without leaving this page."
            )
            expected_seo_outcome = (
                f"Rank improvement of +3 to +7 spots, raising search position onto the first page of Google."
            )
            expected_business_outcome = (
                f"Estimated monthly organic traffic increase of {(wk.impressions * 0.08):.0f} additional visitors, "
                f"substantially growing qualified lead generation for your yoga and fitness classes."
            )

            suggested_actions = [
                f"Incorporate the phrase '{k.keyword}' and natural synonyms naturally inside your main headings and early body copy.",
                "Review the top 3 competitor pages currently ranking on Page 1 to ensure your coverage is more thorough.",
                "Add a frequently asked questions (FAQ) section addressing common doubts searchers have about this topic."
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
                    reason=f"Page is appearing in search results for '{k.keyword}' (Position {wk.ranking}) but is hidden on Page 2.",
                    suggested_actions=suggested_actions,
                    page_id=page_id,
                    roi_score=roi_score,
                    why_it_matters=why_it_matters,
                    expected_seo_outcome=expected_seo_outcome,
                    expected_business_outcome=expected_business_outcome,
                    supporting_data={"keyword": k.keyword, "ranking": wk.ranking, "impressions": wk.impressions, "clicks": wk.clicks}
                )
            )

        return recommendations
