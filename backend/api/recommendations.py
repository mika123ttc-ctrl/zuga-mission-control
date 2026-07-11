from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.session import get_db
from backend.models.recommendation import Recommendation
from backend.recommendations.engine import RecommendationEngine
from backend.recommendations.schemas import (
    GenerateRequest,
    RecommendationDB,
    RecommendationOutput,
)

router = APIRouter(prefix="/recommendations")


@router.post("/generate", response_model=List[RecommendationOutput])
def generate_recommendations(
    payload: GenerateRequest,
    db: Session = Depends(get_db)
):
    """
    Triggers the rule-based AI Recommendation Engine for a specific website.
    Runs modular heuristics, calculates weighted opportunity scores,
    persists results to the database, and returns the ranked recommendations.
    """
    engine = RecommendationEngine()
    try:
        recommendations = engine.generate_recommendations(
            session=db,
            website_id=payload.website_id,
            persist=True
        )
        return recommendations
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate recommendations: {str(e)}"
        )


@router.get("", response_model=List[RecommendationDB])
def list_recommendations(
    website_id: Optional[int] = Query(None, description="Filter by website ID"),
    category: Optional[str] = Query(None, description="Filter by category"),
    status: Optional[str] = Query(None, description="Filter by status (e.g. Todo, In Progress, Done)"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Retrieves all recommendations with optional filters for website, category, and status.
    Results are returned prioritized by opportunity/ROI score (descending).
    """
    query = db.query(Recommendation)

    if website_id is not None:
        query = query.filter(Recommendation.website_id == website_id)
    if category is not None:
        query = query.filter(Recommendation.category == category)
    if status is not None:
        query = query.filter(Recommendation.status == status)

    # Order by opportunity score (roi_score) descending
    query = query.order_by(Recommendation.roi_score.desc())

    # Pagination
    results = query.offset(offset).limit(limit).all()
    return results


@router.get("/{id}", response_model=RecommendationDB)
def get_recommendation(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Fetches a specific recommendation by its ID.
    Raises a 404 error if not found.
    """
    rec = db.query(Recommendation).filter(Recommendation.id == id).first()
    if not rec:
        raise HTTPException(
            status_code=404,
            detail=f"Recommendation with ID {id} not found"
        )
    return rec
