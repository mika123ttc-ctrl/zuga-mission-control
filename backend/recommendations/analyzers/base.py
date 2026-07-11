from typing import List, Optional
from sqlalchemy.orm import Session
from backend.recommendations.schemas import ScoringWeights, OpportunityScoreDetails, RecommendationOutput


class BaseAnalyzer:
    """Base class for modular rule-based recommendation analyzers."""

    category: str = "General"

    def __init__(self, weights: Optional[ScoringWeights] = None):
        self.weights = weights or ScoringWeights()

    def analyze(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        """Analyze the database for this specific category and return generated recommendations."""
        raise NotImplementedError("Subclasses must implement analyze()")

    def calculate_opportunity_score(
        self,
        traffic_opportunity: int,  # 1-100
        business_value: int,       # 1-100
        estimated_effort: int,     # 1-100 (where ease_of_implementation is 100 - estimated_effort)
        confidence: float,         # 0.0 to 1.0
    ) -> OpportunityScoreDetails:
        """
        Calculates the weighted Opportunity Score based on configuration.
        Opportunity Score =
          0.35 * Traffic Opportunity +
          0.25 * Business Value +
          0.20 * Ease of Implementation (100 - Effort) +
          0.20 * (Confidence * 100)
        """
        ease_of_implementation = max(1, min(100, 100 - estimated_effort))
        confidence_scaled = confidence * 100.0

        score = (
            (self.weights.traffic_opportunity * traffic_opportunity) +
            (self.weights.business_value * business_value) +
            (self.weights.ease_of_implementation * ease_of_implementation) +
            (self.weights.confidence * confidence_scaled)
        )

        final_score = max(0, min(100, int(round(score))))

        return OpportunityScoreDetails(
            opportunity_score=final_score,
            estimated_impact=traffic_opportunity,  # directly proportional to traffic opportunity
            estimated_effort=estimated_effort,
            confidence=confidence
        )

    def get_difficulty_string(self, estimated_effort: int) -> str:
        """Helper to map numerical effort (1-100) to Easy, Medium, Hard string."""
        if estimated_effort <= 35:
            return "Easy"
        elif estimated_effort <= 70:
            return "Medium"
        else:
            return "Hard"
