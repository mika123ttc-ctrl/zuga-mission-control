from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.crawlers.site_crawler import run_crawler_sync
from backend.database.session import get_db
from backend.models.crawl_job import CrawlJob
from backend.models.page import Page
from backend.models.website import Website

router = APIRouter(prefix="/crawl")


# --- Schemas ---


class CrawlRequest(BaseModel):
    website_id: int
    max_pages: Optional[int] = Field(100, description="Maximum pages to crawl")


class CrawlJobResponse(BaseModel):
    id: int
    website_id: int
    status: str
    total_pages: int
    remaining_pages: int
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PageCrawlResponse(BaseModel):
    id: int
    website_id: int
    url: str
    status_code: Optional[int] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    h1_header: Optional[str] = None
    word_count: int
    is_indexable: bool
    canonical_url: Optional[str] = None
    inlinks_count: int
    outlinks_count: int
    response_time: Optional[float] = None
    last_modified: Optional[str] = None
    h2s: Optional[List[str]] = None
    external_links: Optional[List[str]] = None
    images_data: Optional[List[dict]] = None

    model_config = {"from_attributes": True}


# --- Endpoints ---


@router.post("", response_model=CrawlJobResponse, status_code=202)
def start_crawl(
    payload: CrawlRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Triggers an asynchronous website crawl starting from the website's homepage.
    Updates progress state in a CrawlJob and automatically generates recommendations on completion.
    """
    # 1. Verify website exists
    website = db.query(Website).filter(Website.id == payload.website_id).first()
    if not website:
        raise HTTPException(
            status_code=404, detail=f"Website with ID {payload.website_id} not found."
        )

    # 2. Check if a crawl is already running for this website
    active_job = (
        db.query(CrawlJob)
        .filter(CrawlJob.website_id == payload.website_id, CrawlJob.status == "running")
        .first()
    )
    if active_job:
        raise HTTPException(
            status_code=409,
            detail=f"A crawl job is already running for website ID {payload.website_id}.",
        )

    # 3. Create a new queued CrawlJob
    job = CrawlJob(
        website_id=payload.website_id, status="queued", total_pages=0, remaining_pages=0
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # 4. Trigger the crawler as a background task
    background_tasks.add_task(
        run_crawler_sync,
        website_id=payload.website_id,
        job_id=job.id,
        max_pages=payload.max_pages,
    )

    return job


@router.get("/status", response_model=CrawlJobResponse)
def get_crawl_status(
    job_id: Optional[int] = Query(None, description="Filter by crawl job ID"),
    website_id: Optional[int] = Query(
        None, description="Get the latest crawl job status for a website"
    ),
    db: Session = Depends(get_db),
):
    """
    Retrieves the status and progress metrics of a crawl job.
    Supports querying by job_id or returning the latest job for a website_id.
    """
    if job_id is not None:
        job = db.query(CrawlJob).filter(CrawlJob.id == job_id).first()
        if not job:
            raise HTTPException(
                status_code=404, detail=f"Crawl job with ID {job_id} not found."
            )
        return job

    if website_id is not None:
        job = (
            db.query(CrawlJob)
            .filter(CrawlJob.website_id == website_id)
            .order_by(CrawlJob.id.desc())
            .first()
        )
        if not job:
            raise HTTPException(
                status_code=404,
                detail=f"No crawl jobs found for website ID {website_id}.",
            )
        return job

    # If neither is provided, we can raise a 400 or return the latest job overall.
    # Let's raise a 400 to guide the client.
    raise HTTPException(
        status_code=400,
        detail="Must provide either job_id or website_id query parameter.",
    )


@router.get("/results", response_model=List[PageCrawlResponse])
def get_crawl_results(
    job_id: Optional[int] = Query(None, description="Filter by crawl job ID"),
    website_id: Optional[int] = Query(None, description="Filter by website ID"),
    db: Session = Depends(get_db),
):
    """
    Retrieves the parsed/crawled pages and metrics for a website or crawl job.
    """
    target_website_id = None

    if job_id is not None:
        job = db.query(CrawlJob).filter(CrawlJob.id == job_id).first()
        if not job:
            raise HTTPException(
                status_code=404, detail=f"Crawl job with ID {job_id} not found."
            )
        target_website_id = job.website_id

    elif website_id is not None:
        target_website_id = website_id

    if target_website_id is None:
        raise HTTPException(
            status_code=400,
            detail="Must provide either job_id or website_id query parameter.",
        )

    # Fetch and return pages
    pages = db.query(Page).filter(Page.website_id == target_website_id).all()
    return pages
