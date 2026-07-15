import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.database.metadata  # noqa: F401
from backend.crawlers.site_crawler import (
    SiteCrawler,
    extract_schema_types,
)
from backend.database.session import Base
from backend.models.crawl_job import CrawlJob
from backend.models.page import InternalLink, Page, SchemaMarkup
from backend.models.website import Website
from backend.models.workspace import Workspace

TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(name="db")
def db_fixture():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # Create dummy workspace and website
        workspace = Workspace(id=1, name="Test Workspace")
        db.add(workspace)
        db.commit()

        website = Website(
            id=1,
            workspace_id=1,
            domain="testsite.com",
            name="Test Website",
            is_active=True,
        )
        db.add(website)
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def test_extract_schema_types():
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Zuga Fitness",
        "logo": {"@type": "ImageObject", "url": "https://testsite.com/logo.png"},
    }
    types = extract_schema_types(data)
    assert "Organization" in types
    assert "ImageObject" in types
    assert len(types) == 2


@pytest.mark.asyncio
async def test_crawler_execution_basic(db, monkeypatch):
    # Setup test DB override for crawler SessionLocal
    monkeypatch.setattr("backend.crawlers.site_crawler.SessionLocal", lambda: db)

    # 1. Create crawl job
    job = CrawlJob(id=1, website_id=1, status="queued")
    db.add(job)
    db.commit()

    crawler = SiteCrawler(website_id=1, job_id=1, max_pages=5)
    crawler.domain = "testsite.com"
    crawler.start_url = "https://testsite.com"

    # Mock fetch_robots_txt & fetch_sitemaps to do nothing
    async def mock_robots(self, client):
        pass

    async def mock_sitemaps(self, client):
        pass

    monkeypatch.setattr(SiteCrawler, "fetch_robots_txt", mock_robots)
    monkeypatch.setattr(SiteCrawler, "fetch_sitemaps", mock_sitemaps)

    # Mock crawl_page to return pre-baked data
    async def mock_crawl_page(self, url, client):
        if url == "https://testsite.com":
            return {
                "url": url,
                "status_code": 200,
                "title": "Home - Test Site",
                "meta_description": "Our test site description",
                "h1": "Welcome to Test Site",
                "h2s": ["Feature One", "Feature Two"],
                "canonical": "https://testsite.com",
                "word_count": 150,
                "external_links": ["https://external.com"],
                "images": [
                    {
                        "url": "https://testsite.com/image.jpg",
                        "alt": "A beautiful photo",
                    },
                    {"url": "https://testsite.com/no-alt.jpg", "alt": None},
                ],
                "schemas": [
                    {
                        "types": ["Organization"],
                        "json": {"@type": "Organization", "name": "Test Org"},
                    }
                ],
                "last_modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                "response_time": 0.12,
            }
        return {
            "url": url,
            "status_code": 404,
            "title": "Not Found",
            "meta_description": None,
            "h1": None,
            "h2s": [],
            "canonical": None,
            "word_count": 0,
            "external_links": [],
            "images": [],
            "schemas": [],
            "last_modified": None,
            "response_time": 0.05,
        }

    monkeypatch.setattr(SiteCrawler, "crawl_page", mock_crawl_page)

    # Run execution
    await crawler.execute_crawl()

    # 2. Assert Page results
    pages = db.query(Page).all()
    assert len(pages) == 1
    page = pages[0]
    assert page.url == "https://testsite.com"
    assert page.status_code == 200
    assert page.meta_title == "Home - Test Site"
    assert page.meta_description == "Our test site description"
    assert page.h1_header == "Welcome to Test Site"
    assert page.word_count == 150
    assert page.canonical_url == "https://testsite.com"
    assert page.last_modified == "Wed, 21 Oct 2015 07:28:00 GMT"
    assert page.response_time == 0.12
    assert page.h2s == ["Feature One", "Feature Two"]
    assert page.external_links == ["https://external.com"]
    assert len(page.images_data) == 2
    assert page.images_data[0]["alt"] == "A beautiful photo"
    assert page.images_data[1]["alt"] is None

    # 3. Assert SchemaMarkup record
    schemas = db.query(SchemaMarkup).filter(SchemaMarkup.page_id == page.id).all()
    assert len(schemas) == 1
    assert schemas[0].schema_type == "Organization"
    assert schemas[0].json_data == {"@type": "Organization", "name": "Test Org"}

    # 4. Assert CrawlJob completion
    job_db = db.query(CrawlJob).filter(CrawlJob.id == 1).first()
    assert job_db.status == "completed"
    assert job_db.finished_at is not None


def test_crawl_issues_rule(db):
    from backend.recommendations.rules.crawl_issues import CrawlIssuesRule

    # Create Pages
    # 1. Page with missing alt and missing schema
    p1 = Page(
        id=10,
        website_id=1,
        url="https://testsite.com/p1",
        status_code=200,
        is_indexable=True,
        images_data=[
            {"url": "img1.png", "alt": ""},
            {"url": "img2.png", "alt": "Valid Alt"},
        ],
    )
    # 2. Page with dead internal link and orphan page
    p2 = Page(
        id=20,
        website_id=1,
        url="https://testsite.com/p2",
        status_code=200,
        is_indexable=True,
        inlinks_count=0,  # orphan
        images_data=[],
    )
    # 3. Dead page
    p3 = Page(
        id=30,
        website_id=1,
        url="https://testsite.com/p3",
        status_code=404,
        is_indexable=False,
    )
    db.add_all([p1, p2, p3])
    db.commit()

    # Link from p1 to dead p3
    link = InternalLink(
        id=100,
        website_id=1,
        source_page_id=10,
        target_page_id=30,
        anchor_text="Dead link",
    )
    db.add(link)
    db.commit()

    # Run Rule
    rule = CrawlIssuesRule()
    recs = rule.run(db, website_id=1)

    # We expect:
    # - Broken links rec on /p1
    # - Orphan page rec on /p2
    # - Missing alt text on /p1
    # - Missing schema on /p1 and /p2
    rec_titles = [r.title for r in recs]
    assert any("Repair broken internal links" in t for t in rec_titles)
    assert any("orphaned" in t.lower() for t in rec_titles)
    assert any("alt text" in t.lower() for t in rec_titles)
    assert any("schema markup" in t.lower() for t in rec_titles)


def test_crawl_api_endpoints(db, monkeypatch):
    from fastapi.testclient import TestClient

    from backend.app.main import app
    from backend.database.session import get_db

    # Override crawler database session to use the test database
    monkeypatch.setattr("backend.crawlers.site_crawler.SessionLocal", lambda: db)

    # Override get_db dependency
    app.dependency_overrides[get_db] = lambda: db
    client = TestClient(app)

    try:
        # 1. Test POST /api/v1/crawl with invalid website ID
        response = client.post("/api/v1/crawl", json={"website_id": 999})
        assert response.status_code == 404

        # 2. Test POST /api/v1/crawl with valid website ID
        response = client.post("/api/v1/crawl", json={"website_id": 1, "max_pages": 5})
        assert response.status_code == 202
        data = response.json()
        assert data["website_id"] == 1
        assert data["status"] == "queued"
        job_id = data["id"]

        # 3. Test GET /api/v1/crawl/status with job_id
        response = client.get(f"/api/v1/crawl/status?job_id={job_id}")
        assert response.status_code == 200
        assert response.json()["id"] == job_id

        # 4. Test GET /api/v1/crawl/status with website_id
        response = client.get("/api/v1/crawl/status?website_id=1")
        assert response.status_code == 200
        assert response.json()["id"] == job_id

        # 5. Test GET /api/v1/crawl/results with website_id
        response = client.get("/api/v1/crawl/results?website_id=1")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    finally:
        app.dependency_overrides.clear()
