from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ScoringWeights(BaseModel):
    """Configurable weights for the Weighted Opportunity Score formula."""

    traffic_opportunity: float = Field(
        0.35, description="Weight for Traffic Opportunity (0-1)"
    )
    business_value: float = Field(0.25, description="Weight for Business Value (0-1)")
    ease_of_implementation: float = Field(
        0.20, description="Weight for Ease of Implementation (0-1)"
    )
    confidence: float = Field(0.20, description="Weight for Confidence (0-1)")


class OpportunityScoreDetails(BaseModel):
    """Detailed scores computed by the scoring engine."""

    opportunity_score: int = Field(
        ..., ge=0, le=100, description="Weighted opportunity score (0-100)"
    )
    estimated_impact: int = Field(
        ..., ge=1, le=100, description="Estimated impact score (1-100)"
    )
    estimated_effort: int = Field(
        ..., ge=1, le=100, description="Estimated effort score (1-100)"
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )


class RecommendationOutput(BaseModel):
    """Standardized representation of a generated recommendation."""

    title: str
    description: str
    category: str  # Content, Technical SEO, Internal Linking, etc.
    priority: int = Field(..., ge=1, le=100)
    estimated_impact: int = Field(..., ge=1, le=100)
    difficulty: str  # Easy, Medium, Hard
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    reason: str
    suggested_actions: List[str]
    page_id: Optional[int] = None
    roi_score: int  # Opportunity score (0-100)

    # Extended fields
    why_it_matters: Optional[str] = None
    expected_seo_outcome: Optional[str] = None
    expected_business_outcome: Optional[str] = None
    supporting_data: Optional[Dict[str, Any]] = None


class RecommendationDB(BaseModel):
    """Schema representing a persisted recommendation record in the database."""

    id: int
    website_id: int
    page_id: Optional[int] = None
    title: str
    description: str
    category: str
    priority: Optional[int] = None
    estimated_impact: Optional[int] = None
    difficulty: Optional[str] = None
    confidence_score: Optional[float] = None
    reason: Optional[str] = None
    suggested_actions: Optional[List[str]] = None
    roi_score: int
    status: str
    action_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    # Extended fields
    why_it_matters: Optional[str] = None
    expected_seo_outcome: Optional[str] = None
    expected_business_outcome: Optional[str] = None
    supporting_data: Optional[Dict[str, Any]] = None

    model_config = {"from_attributes": True}


class GenerateRequest(BaseModel):
    """Request body schema for triggering recommendation generation."""

    website_id: int
