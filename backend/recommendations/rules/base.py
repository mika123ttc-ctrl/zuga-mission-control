from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from backend.recommendations.schemas import RecommendationOutput, ScoringWeights

class BaseRule:
    """Base class for modular independent recommendation rules."""

    name: str = "Base Rule"
    category: str = "General"

    def __init__(self, weights: Optional[ScoringWeights] = None):
        self.weights = weights or ScoringWeights()

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        """Executes the rule logic and returns generated recommendations."""
        raise NotImplementedError("Subclasses must implement run()")

    def map_impact(self, rating: str) -> int:
        """Maps Impact rating to numerical value (1-100)."""
        mapping = {
            "Very High": 95,
            "High": 80,
            "Medium": 60,
            "Low": 40,
            "Very Low": 20
        }
        return mapping.get(rating, 50)

    def map_effort(self, rating: str) -> int:
        """Maps Effort rating to numerical value (1-100)."""
        mapping = {
            "Very Easy": 20,
            "Easy": 40,
            "Medium": 60,
            "Hard": 80,
            "Very Hard": 100
        }
        return mapping.get(rating, 50)

    def calculate_priority_score(
        self,
        impact_rating: str,  # Very High, High, Medium, Low, Very Low
        effort_rating: str,  # Very Easy, Easy, Medium, Hard, Very Hard
        confidence_percent: float,  # 0.0 to 100.0 or 0.0 to 1.0
        business_value_rating: str = "Medium"
    ) -> int:
        """
        Calculates the Priority Score (0-100) based on configurable weights.
        Score = 0.35 * Impact + 0.25 * Business_Value + 0.20 * Ease (100 - Effort) + 0.20 * Confidence
        """
        impact_val = self.map_impact(impact_rating)
        effort_val = self.map_effort(effort_rating)
        ease_val = max(1, min(100, 100 - effort_val))

        # Confidence value mapped out of 100
        conf_val = confidence_percent if confidence_percent > 1.0 else (confidence_percent * 100.0)
        conf_val = max(0.0, min(100.0, conf_val))

        # Business value mapping
        biz_val = self.map_impact(business_value_rating)

        score = (
            (self.weights.traffic_opportunity * impact_val)
            + (self.weights.business_value * biz_val)
            + (self.weights.ease_of_implementation * ease_val)
            + (self.weights.confidence * conf_val)
        )
        return max(1, min(100, int(round(score))))
