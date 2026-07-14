from typing import List, Optional

from sqlalchemy.orm import Session

from backend.models.recommendation import Recommendation
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.rules.cannibalization import CannibalizationRule
from backend.recommendations.rules.crawl_issues import CrawlIssuesRule
from backend.recommendations.rules.duplicate_metadata import DuplicateMetadataRule
from backend.recommendations.rules.internal_links import InternalLinksRule
from backend.recommendations.rules.keyword_opportunities import KeywordOpportunitiesRule
from backend.recommendations.rules.low_ctr import LowCTRRule
from backend.recommendations.rules.missing_metadata import MissingMetadataRule
from backend.recommendations.rules.outdated_content import OutdatedContentRule
from backend.recommendations.rules.technical_seo import TechnicalSEORule
from backend.recommendations.rules.thin_content import ThinContentRule
from backend.recommendations.schemas import RecommendationOutput, ScoringWeights


class RecommendationEngine:
    """Core orchestrator engine that executes modular independent rules."""

    def __init__(self, weights: Optional[ScoringWeights] = None):
        self.weights = weights or ScoringWeights()
        self.rules: List[BaseRule] = []
        self._register_default_rules()

    def register_rule(self, rule: BaseRule) -> None:
        """Allows dynamic registration of new independent recommendation rules."""
        self.rules.append(rule)

    def _register_default_rules(self) -> None:
        """Registers the 10 core MVP decoupled rules."""
        self.register_rule(KeywordOpportunitiesRule(weights=self.weights))
        self.register_rule(LowCTRRule(weights=self.weights))
        self.register_rule(ThinContentRule(weights=self.weights))
        self.register_rule(MissingMetadataRule(weights=self.weights))
        self.register_rule(DuplicateMetadataRule(weights=self.weights))
        self.register_rule(InternalLinksRule(weights=self.weights))
        self.register_rule(OutdatedContentRule(weights=self.weights))
        self.register_rule(CannibalizationRule(weights=self.weights))
        self.register_rule(TechnicalSEORule(weights=self.weights))
        self.register_rule(CrawlIssuesRule(weights=self.weights))

    def generate_recommendations(
        self, session: Session, website_id: int, persist: bool = True
    ) -> List[RecommendationOutput]:
        """
        Executes all registered rules, aggregates, sorts by opportunity score,
        and optionally persists them to the database.
        """
        all_recommendations: List[RecommendationOutput] = []

        for rule in self.rules:
            try:
                results = rule.run(session, website_id)
                all_recommendations.extend(results)
            except Exception as e:
                # Log error and continue to ensure engine resilience
                import logging

                logging.getLogger(__name__).error(
                    f"Error in rule {rule.__class__.__name__}: {str(e)}",
                    exc_info=True,
                )

        # Rank recommendations by opportunity score (roi_score) descending
        all_recommendations.sort(key=lambda r: r.roi_score, reverse=True)

        if persist:
            # 1. Clear existing recommendations in 'Todo' status for this website
            # to prevent overlapping or duplicate active recommendations
            session.query(Recommendation).filter(
                Recommendation.website_id == website_id, Recommendation.status == "Todo"
            ).delete()

            # 2. Persist newly ranked recommendations
            for rec in all_recommendations:
                db_rec = Recommendation(
                    website_id=website_id,
                    page_id=rec.page_id,
                    title=rec.title,
                    description=rec.description,
                    category=rec.category,
                    impact=str(rec.estimated_impact),  # keep legacy or mapped
                    roi_score=rec.roi_score,
                    status="Todo",
                    priority=rec.priority,
                    estimated_impact=rec.estimated_impact,
                    difficulty=rec.difficulty,
                    confidence_score=rec.confidence_score,
                    reason=rec.reason,
                    suggested_actions=rec.suggested_actions,
                    why_it_matters=rec.why_it_matters,
                    expected_seo_outcome=rec.expected_seo_outcome,
                    expected_business_outcome=rec.expected_business_outcome,
                    supporting_data=rec.supporting_data,
                )
                session.add(db_rec)

            session.commit()

        return all_recommendations
