from collections import defaultdict
from typing import List
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.models.keyword import Keyword, SERPRanking
from backend.models.search_console import GSCData
from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class CannibalizationRule(BaseRule):
    """Detects multiple URLs competing/ranking for the exact same search query."""

    name = "Cannibalization"
    category = "Keyword Optimization"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Find keywords with multiple ranking URLs in SERPRanking
        cannibalized_serp = (
            session.query(
                SERPRanking.keyword_id,
                func.count(func.distinct(SERPRanking.url)).label("url_count")
            )
            .filter(SERPRanking.website_id == website_id)
            .group_by(SERPRanking.keyword_id)
            .having(func.count(func.distinct(SERPRanking.url)) > 1)
            .all()
        )

        processed_keywords = set()

        for kw_id, url_count in cannibalized_serp:
            k = session.query(Keyword).filter(Keyword.id == kw_id).first()
            if not k:
                continue

            processed_keywords.add(kw_id)

            urls = (
                session.query(SERPRanking.url)
                .filter(SERPRanking.website_id == website_id)
                .filter(SERPRanking.keyword_id == kw_id)
                .distinct()
                .all()
            )
            url_list = [u[0] for u in urls if u[0]]

            impact_level = "High"
            effort_level = "Hard"
            confidence = 85.0

            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="High"
            )

            title = f"Consolidate pages competing for the same user search '{k.keyword}'"
            description = (
                f"Multiple pages on your site ({', '.join(url_list[:3])}) are competing against "
                f"each other for the exact same search query '{k.keyword}'. This splits your organic authority "
                f"and confuses Google on which page to display."
            )
            why_it_matters = (
                f"Why did I get this? We discovered that {url_count} different URLs are competing for the exact same search query '{k.keyword}'.\n\n"
                f"Why does it matter? When you have multiple pages targeting the same topic, they steal link authority "
                f"from each other. Google often struggles to decide which page is better and may penalize or suppress both pages.\n\n"
                f"What happens if I ignore it? Both pages will remain stuck at lower ranking positions, splitting your organic traffic.\n\n"
                f"How do I fix it? Designate one high-authority page as your main 'master' target, merge the best content onto it, "
                f"and redirect or canonicalize the secondary pages."
            )
            expected_seo_outcome = (
                "Consolidation of search signals onto a single master page, unlocking substantial first-page ranking gains."
            )
            expected_business_outcome = (
                "Concentrated traffic flow landing directly on your highest-converting program page, driving more course registrations."
            )

            suggested_actions = [
                "Select one primary 'master' page as the main target for this keyword.",
                "Consolidate any helpful information or unique insights from other competing pages onto the master page.",
                "Set up 301 redirects or canonical tags pointing to the master page if they are clone pages."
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
                    reason=f"Multiple pages are ranking simultaneously for query '{k.keyword}' in search results.",
                    suggested_actions=suggested_actions,
                    page_id=None,
                    roi_score=roi_score,
                    why_it_matters=why_it_matters,
                    expected_seo_outcome=expected_seo_outcome,
                    expected_business_outcome=expected_business_outcome,
                    supporting_data={"keyword": k.keyword, "competing_urls": url_list}
                )
            )

        # Fallback check on GSCData
        cannibalized_gsc = (
            session.query(
                GSCData.keyword_id,
                func.count(func.distinct(GSCData.page_id)).label("page_count")
            )
            .filter(GSCData.website_id == website_id)
            .filter(GSCData.keyword_id != None)
            .filter(GSCData.page_id != None)
            .group_by(GSCData.keyword_id)
            .having(func.count(func.distinct(GSCData.page_id)) > 1)
            .all()
        )

        for kw_id, p_count in cannibalized_gsc:
            if kw_id in processed_keywords:
                continue

            k = session.query(Keyword).filter(Keyword.id == kw_id).first()
            if not k:
                continue

            pages = (
                session.query(Page)
                .join(GSCData, Page.id == GSCData.page_id)
                .filter(GSCData.website_id == website_id)
                .filter(GSCData.keyword_id == kw_id)
                .distinct()
                .all()
            )
            url_list = [p.url for p in pages]

            impact_level = "High"
            effort_level = "Hard"
            confidence = 80.0

            roi_score = self.calculate_priority_score(
                impact_rating=impact_level,
                effort_rating=effort_level,
                confidence_percent=confidence,
                business_value_rating="High"
            )

            title = f"Consolidate search impressions competing for '{k.keyword}'"
            description = (
                f"Google Search Console data reveals that {p_count} different pages are receiving "
                f"impressions for the query '{k.keyword}': {', '.join(url_list[:3])}."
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
                    reason=f"Google recorded search impressions across {p_count} different pages for query '{k.keyword}'.",
                    suggested_actions=[
                        "Designate a single primary content page as the target for this query.",
                        "Re-optimize secondary pages to target distinct, non-overlapping search intent."
                    ],
                    page_id=None,
                    roi_score=roi_score,
                    why_it_matters=(
                        f"Why did I get this? GSC registered impressions across {p_count} different pages for query '{k.keyword}'.\n\n"
                        f"Why does it matter? Competing pages dilute your site authority and signal confusion to search engines.\n\n"
                        f"What happens if I ignore it? Both pages remain stuck at lower ranking positions, splitting search traffic.\n\n"
                        f"How do I fix it? Focus your topical signals on a single master page."
                    ),
                    expected_seo_outcome="Consolidated SEO visibility and stable Page 1 ranking.",
                    expected_business_outcome="Higher lead conversions on the master target page.",
                    supporting_data={"keyword": k.keyword, "competing_urls": url_list}
                )
            )

        return recommendations
