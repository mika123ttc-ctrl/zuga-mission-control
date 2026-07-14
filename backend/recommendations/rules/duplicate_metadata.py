from collections import defaultdict
from typing import List

from sqlalchemy.orm import Session

from backend.models.page import Page
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput


class DuplicateMetadataRule(BaseRule):
    """Detects duplicate Title tags, Meta Descriptions, and H1 headlines across active pages."""

    name = "Duplicate Metadata"
    category = "Technical SEO"

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # Fetch indexable pages
        pages = (
            session.query(Page)
            .filter(Page.website_id == website_id)
            .filter(Page.is_indexable)
            .filter(Page.status_code == 200)
            .all()
        )

        title_map = defaultdict(list)
        desc_map = defaultdict(list)
        h1_map = defaultdict(list)

        for p in pages:
            if p.meta_title and p.meta_title.strip():
                title_map[p.meta_title.strip()].append(p)
            if p.meta_description and p.meta_description.strip():
                desc_map[p.meta_description.strip()].append(p)
            if p.h1_header and p.h1_header.strip():
                h1_map[p.h1_header.strip()].append(p)

        # Flag duplicate titles
        for title_str, plist in title_map.items():
            if len(plist) > 1:
                urls = [p.url for p in plist]
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 85.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                title_rec = f"Differentiate duplicate search titles: '{title_str}'"
                desc_rec = (
                    f"The exact same search title '{title_str}' is used across {len(plist)} pages: {', '.join(urls[:3])}. "
                    f"Identical titles cause self-competition, confusing search engines on which page is the authority."
                )
                why_it_matters = (
                    f"Why did I get this? Our crawl scan detected that {len(plist)} distinct pages share the exact same title tag: '{title_str}'.\n\n"
                    f"Why does it matter? Every page must have a unique identity. If two pages share a title, Google doesn't know "
                    f"which page is more relevant. It splits your SEO signals, leading to depressed rankings for both.\n\n"
                    f"What happens if I ignore it? Your pages will compete against each other, suppressing your domain's aggregate visibility "
                    f"and wasting user searches.\n\n"
                    f"How do I fix it? Assign a unique title to each page targeting its specific class, timezone, or fitness focus."
                )

                recommendations.append(
                    RecommendationOutput(
                        title=title_rec,
                        description=desc_rec,
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason=f"Found {len(plist)} active pages sharing the identical meta title tag.",
                        suggested_actions=[
                            "Designate one page as the primary authority to keep this title.",
                            "Rewrite titles on other pages to clearly emphasize their unique subtopic or category.",
                            "If pages are accidental clones, consider canonicalizing or setting up a 301 redirect.",
                        ],
                        page_id=plist[0].id,
                        roi_score=roi_score,
                        why_it_matters=why_it_matters,
                        expected_seo_outcome="Eliminated self-competition, leading to clear indexing signals for both pages.",
                        expected_business_outcome="More targeted traffic arriving at pages matching their specific intent.",
                        supporting_data={"title": title_str, "affected_urls": urls},
                    )
                )

        # Flag duplicate meta descriptions
        for desc_str, plist in desc_map.items():
            if len(plist) > 1:
                urls = [p.url for p in plist]
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 80.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Low",
                )

                recommendations.append(
                    RecommendationOutput(
                        title=f"Differentiate duplicate search descriptions across {len(plist)} pages",
                        description=(
                            f"Identical search snippets are used on {len(plist)} pages: {', '.join(urls[:3])}. "
                            f"Sharing snippets reduces your ability to entice clicks for specific user questions."
                        ),
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason=f"Found {len(plist)} pages with identical meta descriptions.",
                        suggested_actions=[
                            "Customize the search description for each page to match its distinct topic.",
                            "Include distinct, persuasive value hooks customized for each page.",
                        ],
                        page_id=plist[0].id,
                        roi_score=roi_score,
                        why_it_matters=(
                            f"Why did I get this? {len(plist)} pages share the exact same meta description text.\n\n"
                            f"Why does it matter? Meta descriptions influence user click rates. A duplicate snippet fails "
                            f"to describe the unique value of each individual page.\n\n"
                            f"What happens if I ignore it? Search engines will often ignore your description and auto-generate "
                            f"unattractive snippets, lowering your overall click conversion.\n\n"
                            f"How do I fix it? Assign custom, inviting meta descriptions to each page."
                        ),
                        expected_seo_outcome="Unique, inviting organic search result presentation.",
                        expected_business_outcome="Higher user click rates directly onto your class guides.",
                        supporting_data={
                            "meta_description": desc_str,
                            "affected_urls": urls,
                        },
                    )
                )

        # Flag duplicate H1s
        for h1_str, plist in h1_map.items():
            if len(plist) > 1:
                urls = [p.url for p in plist]
                impact_level = "Medium"
                effort_level = "Easy"
                confidence = 80.0

                roi_score = self.calculate_priority_score(
                    impact_rating=impact_level,
                    effort_rating=effort_level,
                    confidence_percent=confidence,
                    business_value_rating="Medium",
                )

                recommendations.append(
                    RecommendationOutput(
                        title=f"Differentiate duplicate main headlines: '{h1_str}'",
                        description=(
                            f"Multiple pages ({', '.join(urls[:3])}) use the exact same primary on-page headline '{h1_str}'. "
                            f"Every page should feature a unique headline to signify its distinct purpose."
                        ),
                        category=self.category,
                        priority=roi_score,
                        estimated_impact=self.map_impact(impact_level),
                        difficulty=effort_level,
                        confidence_score=confidence / 100.0,
                        reason=f"Found {len(plist)} pages with duplicate H1 headings.",
                        suggested_actions=[
                            "Differentiate the main H1 heading of each page to fit its exact focus.",
                            "Incorporate specific primary keywords into each headline to maximize relevance.",
                        ],
                        page_id=plist[0].id,
                        roi_score=roi_score,
                        why_it_matters=(
                            f"Why did I get this? Multiple pages share the same main headline tag: '{h1_str}'.\n\n"
                            f"Why does it matter? Headlines are key semantic cues. Shared headlines weaken the distinct purpose of each page.\n\n"
                            f"What happens if I ignore it? Search engines struggle to differentiate your services, diluting your page-specific relevance.\n\n"
                            f"How do I fix it? Set unique, descriptive headlines for each page."
                        ),
                        expected_seo_outcome="Clear topical differentiation across all of your key pages.",
                        expected_business_outcome="Better relevance matching, keeping fitness readers on-page longer.",
                        supporting_data={"h1": h1_str, "affected_urls": urls},
                    )
                )

        return recommendations
