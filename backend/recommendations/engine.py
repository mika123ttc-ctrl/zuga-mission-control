from typing import List, Optional
from sqlalchemy.orm import Session

from backend.models.recommendation import Recommendation
from backend.recommendations.schemas import ScoringWeights, RecommendationOutput
from backend.recommendations.analyzers.base import BaseAnalyzer
from backend.recommendations.analyzers.content import ContentAnalyzer
from backend.recommendations.analyzers.technical_seo import TechnicalSEOAnalyzer
from backend.recommendations.analyzers.internal_links import InternalLinkAnalyzer
from backend.recommendations.analyzers.keyword_optimization import KeywordOptimizationAnalyzer
from backend.recommendations.analyzers.ctr_optimization import CTROptimizationAnalyzer
from backend.recommendations.analyzers.schema import SchemaAnalyzer
from backend.recommendations.analyzers.backlinks import BacklinkAnalyzer
from backend.recommendations.analyzers.competitor_gap import CompetitorGapAnalyzer


class RecommendationEngine:
    """Core orchestrator engine that executes modular analyzers, scores recommendations, and manages persistence."""

    def __init__(self, weights: Optional[ScoringWeights] = None):
        self.weights = weights or ScoringWeights()
        self.analyzers: List[BaseAnalyzer] = []
        self._register_default_analyzers()

    def register_analyzer(self, analyzer: BaseAnalyzer) -> None:
        """Allows dynamic registration of new analytical categories or rules."""
        self.analyzers.append(analyzer)

    def _register_default_analyzers(self) -> None:
        """Registers the 8 core MVP rule-based analyzers."""
        self.register_analyzer(ContentAnalyzer(self.weights))
        self.register_analyzer(TechnicalSEOAnalyzer(self.weights))
        self.register_analyzer(InternalLinkAnalyzer(self.weights))
        self.register_analyzer(KeywordOptimizationAnalyzer(self.weights))
        self.register_analyzer(CTROptimizationAnalyzer(self.weights))
        self.register_analyzer(SchemaAnalyzer(self.weights))
        self.register_analyzer(BacklinkAnalyzer(self.weights))
        self.register_analyzer(CompetitorGapAnalyzer(self.weights))

    def generate_recommendations(
        self, session: Session, website_id: int, persist: bool = True
    ) -> List[RecommendationOutput]:
        """
        Executes all registered analyzers, aggregates, sorts by opportunity score,
        and optionally persists them to the database.
        """
        all_recommendations: List[RecommendationOutput] = []

        for analyzer in self.analyzers:
            try:
                results = analyzer.analyze(session, website_id)
                all_recommendations.extend(results)
            except Exception as e:
                # Log error and continue to ensure engine resilience
                import logging
                logging.getLogger(__name__).error(
                    f"Error in analyzer {analyzer.__class__.__name__}: {str(e)}",
                    exc_info=True
                )

        # Rank recommendations by opportunity score (roi_score) descending
        all_recommendations.sort(key=lambda r: r.roi_score, reverse=True)

        if persist:
            # 1. Clear existing recommendations in 'Todo' status for this website
            # to prevent overlapping or duplicate active recommendations
            session.query(Recommendation).filter(
                Recommendation.website_id == website_id,
                Recommendation.status == "Todo"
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
                    suggested_actions=rec.suggested_actions
                )
                session.add(db_rec)

            session.commit()

        return all_recommendations
