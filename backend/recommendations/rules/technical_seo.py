from typing import List
from sqlalchemy.orm import Session
from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class TechnicalSEORule(BaseRule):
    """Detects broken 4xx/5xx pages, redirects, and missing canonical identifiers."""

    name = "Technical SEO"
    category = "Technical SEO"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        pages = session.query(Page).filter(Page.website_id == website_id).all()

        for p in pages:
            # Detect 4XX / 5XX Errors
            if p.status_code and p.status_code >= 400:
                is_5xx = p.status_code >= 500
                err_type = "Server Connection Error" if is_5xx else "Broken / Not Found Page"
                impact_level = "Very High" if is_5xx else "High"
                effort_level = "Easy"
                confidence = 95.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="High"
                )

                title = f"Repair broken page ({p.status_code}) on {p.url}"
                description = (
                    f"This page returned a broken status code of {p.status_code}. "
                    f"Neither search engines nor users can access this page, resulting in lost rankings and traffic."
                )
                why_it_matters = (
                    f"Why did I get this? Our crawl scan hit {p.url} and received a failing status of {p.status_code}.\n\n"
                    f"Why does it matter? Broken pages waste your valuable crawl budget and ruin user experience. "
                    f"If Google hits a broken link repeatedly, it will rapidly de-index it, wasting your built up organic relevance.\n\n"
                    f"What happens if I ignore it? You permanently lose search authority for this URL, and prospective customers "
                    f"will encounter a dead end, leaving your site in frustration.\n\n"
                    f"How do I fix it? Restore the page content if accidentally deleted, check server connectivity, or set up a 301 redirect."
                )
                expected_seo_outcome = "Immediate restoration of search indexing eligibility and crawl pathways."
                expected_business_outcome = "Avoidance of potential client bounce-offs and lost program registrations."

                recommendations.append(
                    RecommendationOutput(
                        title=title,
                        description=description,
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason=f"Page returned a broken HTTP status code ({p.status_code}).",
                        suggested_actions=[
                            "Check if the page has been moved or renamed.",
                            "Restore the page text if it was deleted, or set up a 301 redirect to a relevant live category page."
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome=expected_seo_outcome,
                        expected_business_outcome=expected_business_outcome,
                        supporting_data={"url": p.url, "status_code": p.status_code}
                    )
                )

            # Detect Redirects (3XX Range)
            elif p.status_code and p.status_code >= 300 and p.status_code < 400:
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 85.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium"
                )

                title = f"Point internal links directly to destination instead of redirect on {p.url}"
                description = (
                    f"The page redirects users and search engines with a status of {p.status_code}. "
                    f"While redirects are normal, pointing internal links to redirects slows down load times "
                    f"and wastes crawl efficiency."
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
                        reason=f"Page returned a redirect HTTP status code ({p.status_code}).",
                        suggested_actions=[
                            "Verify that the destination URL is correct and active.",
                            "Update any internal links pointing to this page to point directly to the destination URL instead."
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=(
                            f"Why did I get this? The page is currently redirecting with status {p.status_code}.\n\n"
                            f"Why does it matter? Loading pages through redirects causes delay. Every additional millisecond "
                            f"of loading delay reduces user conversion rates. It also dilutes search authority flow.\n\n"
                            f"What happens if I ignore it? Slow page loading and diluted page-rank flow, reducing user satisfaction.\n\n"
                            f"How do I fix it? Point internal links directly to the target URL."
                        ),
                        expected_seo_outcome="Lower loading latency and consolidated search authority flow.",
                        expected_business_outcome="Frictionless page navigation, keeping fitness readers engaged.",
                        supporting_data={"url": p.url, "status_code": p.status_code}
                    )
                )

            # Detect Missing Canonical URL on Indexable Page
            elif p.is_indexable and (not p.canonical_url or not p.canonical_url.strip()):
                impact_level = "High"
                effort_level = "Easy"
                confidence = 90.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="High"
                )

                title = f"Secure authority on indexable page with missing canonical tag: {p.url}"
                description = (
                    f"This page is indexable but is missing a canonical URL declaration tag. "
                    f"Without this tag, Google may struggle to determine the main version of your page, "
                    f"leading to duplicate content issues."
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
                        reason="Page is indexable but lacks a self-referential or designated canonical tag.",
                        suggested_actions=[
                            "Inject a canonical link element inside the head section of the page HTML.",
                            f"Point the canonical URL directly back to itself: '{p.url}'."
                        ],
                        page_id=p.id,
                        roi_score=roi_score,
                        why_it_matters=(
                            f"Why did I get this? {p.url} lacks a canonical tag.\n\n"
                            f"Why does it matter? Canonical tags tell Google 'this is the primary copy of this page'. "
                            f"If they are missing, Google may index different URL variations separately, "
                            f"diluting your SEO strength across multiple cloned versions.\n\n"
                            f"What happens if I ignore it? Diluted page rankings and potential duplicate content indexing issues.\n\n"
                            f"How do I fix it? Inject a canonical tag pointing back to the page itself."
                        ),
                        expected_seo_outcome="Unambiguous search indexing signals and consolidated search authority.",
                        expected_business_outcome="Higher visibility and ranking stability for this high-intent page.",
                        supporting_data={"url": p.url}
                    )
                )

        return recommendations
