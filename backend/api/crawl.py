import logging
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.crawlers.crawler import AsyncWebsiteCrawler
from backend.database.session import SessionLocal, get_db
from backend.models.page import CrawlJob, Page, PageExternalLink, PageImage, SchemaMarkup
from backend.models.recommendation import Recommendation
from backend.models.website import Website
from backend.recommendations.engine import RecommendationEngine

logger = logging.getLogger("api_crawl")

router = APIRouter(prefix="/crawl", tags=["crawl"])


class CrawlRequest(BaseModel):
    website_url: str = Field(..., description="The seed start URL of the website to crawl.")
    workspace_id: int = Field(..., description="The ID of the Workspace holding this website.")


class CrawlStatusResponse(BaseModel):
    crawl_id: int
    website_id: int
    status: str
    pages_crawled: int
    pages_remaining: int
    percentage: float
    estimated_time_remaining: float
    warning_message: Optional[str] = None
    error_message: Optional[str] = None


async def run_crawl_background(website_id: int, job_id: int, url: str):
    """Executes crawl asynchronously and triggers the recommendation generator on completion."""
    crawler = AsyncWebsiteCrawler(website_id=website_id, crawl_job_id=job_id, start_url=url)
    try:
        await crawler.run()
        # Trigger recommendation engine to evaluate the crawl results
        db = SessionLocal()
        try:
            engine = RecommendationEngine()
            engine.generate_recommendations(db, website_id, persist=True)
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error in background crawl execution: {e}", exc_info=True)
        db = SessionLocal()
        try:
            job = db.query(CrawlJob).filter(CrawlJob.id == job_id).first()
            if job:
                job.status = "failed"
                job.error_message = str(e)
                db.commit()
        finally:
            db.close()


@router.post("", response_model=Dict[str, int])
def start_crawl(
    payload: CrawlRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Starts the crawl of a website starting from its homepage."""
    parsed = urlparse(payload.website_url)
    if not parsed.scheme or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid website_url provided.")

    domain = parsed.netloc.lower()

    # Find or create Website record
    website = db.query(Website).filter(Website.workspace_id == payload.workspace_id, Website.domain == domain).first()
    if not website:
        website = Website(
            workspace_id=payload.workspace_id,
            domain=domain,
            name=f"Crawl Website ({domain})",
            is_active=True,
        )
        db.add(website)
        db.flush()

    # Create a CrawlJob
    job = CrawlJob(
        website_id=website.id,
        status="queued",
        started_at=None,
    )
    db.add(job)
    db.commit()

    # Immediately start the crawl asynchronously in background
    background_tasks.add_task(run_crawl_background, website.id, job.id, payload.website_url)

    return {"crawl_id": job.id}


@router.get("/status/{crawl_id}", response_model=CrawlStatusResponse)
def get_crawl_status(crawl_id: int, db: Session = Depends(get_db)):
    """Returns the current progress state of a crawl execution."""
    job = db.query(CrawlJob).filter(CrawlJob.id == crawl_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Crawl job not found.")

    return CrawlStatusResponse(
        crawl_id=job.id,
        website_id=job.website_id,
        status=job.status,
        pages_crawled=job.pages_crawled,
        pages_remaining=job.pages_remaining,
        percentage=job.percentage,
        estimated_time_remaining=job.estimated_remaining_seconds,
        warning_message=job.warning_message,
        error_message=job.error_message,
    )


@router.get("/results/{crawl_id}", response_model=Dict[str, Any])
def get_crawl_results(crawl_id: int, db: Session = Depends(get_db)):
    """Returns normalized crawl results alongside detected recommendation issues."""
    job = db.query(CrawlJob).filter(CrawlJob.id == crawl_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Crawl job not found.")

    # Retrieve all crawled pages for the website
    pages = db.query(Page).filter(Page.website_id == job.website_id).all()

    results_list = []
    for p in pages:
        # Extract images details
        images = db.query(PageImage).filter(PageImage.page_id == p.id).all()
        # Extract external links details
        ext_links = db.query(PageExternalLink).filter(PageExternalLink.page_id == p.id).all()
        # Extract schema types
        schemas = db.query(SchemaMarkup).filter(SchemaMarkup.page_id == p.id).all()

        results_list.append({
            "url": p.url,
            "status_code": p.status_code,
            "meta_title": p.meta_title,
            "meta_description": p.meta_description,
            "h1": p.h1_header,
            "h2s": p.h2_headers or [],
            "canonical": p.canonical_url,
            "word_count": p.word_count,
            "is_indexable": p.is_indexable,
            "response_time": p.response_time,
            "last_modified": p.last_modified,
            "internal_links_count": p.outlinks_count,
            "inlinks_count": p.inlinks_count,
            "images": [{"url": img.url, "alt_text": img.alt_text} for img in images],
            "external_links": [{"url": ext.url, "anchor_text": ext.anchor_text} for ext in ext_links],
            "schema_types": [s.schema_type for s in schemas],
        })

    # Retrieve generated/detected issues for this website
    recs = db.query(Recommendation).filter(Recommendation.website_id == job.website_id).all()
    issues_list = []
    for r in recs:
        issues_list.append({
            "title": r.title,
            "description": r.description,
            "category": r.category,
            "priority": r.priority,
            "estimated_impact": r.estimated_impact,
            "difficulty": r.difficulty,
            "confidence_score": r.confidence_score,
            "reason": r.reason,
            "suggested_actions": r.suggested_actions,
            "roi_score": r.roi_score,
            "why_it_matters": r.why_it_matters,
            "expected_seo_outcome": r.expected_seo_outcome,
            "expected_business_outcome": r.expected_business_outcome,
            "supporting_data": r.supporting_data,
        })

    return {
        "crawl_id": job.id,
        "website_id": job.website_id,
        "status": job.status,
        "results": results_list,
        "issues_detected": issues_list,
    }
