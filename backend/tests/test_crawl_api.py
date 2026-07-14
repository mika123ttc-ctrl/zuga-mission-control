import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.database.metadata  # noqa: F401
from backend.app.main import app
from backend.core.config import settings
from backend.database.session import Base, get_db
from backend.models.page import CrawlJob, Page, PageImage, PageExternalLink, SchemaMarkup
from backend.models.website import Website
from backend.models.workspace import Workspace

# Set up in-memory SQLite for testing API
TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(name="api_db")
def api_db_fixture():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # Create seed workspace and website
        workspace = Workspace(id=1, name="Zuga Workspace")
        db.add(workspace)
        db.commit()

        website = Website(
            id=1,
            workspace_id=1,
            domain="example.com",
            name="Example Website",
            is_active=True,
        )
        db.add(website)
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(name="client")
def client_fixture(api_db):
    def override_get_db():
        try:
            yield api_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_crawl_flow_endpoints(client, api_db):
    """Integrations tests for start_crawl, get_crawl_status, and get_crawl_results API endpoints."""
    # 1. Trigger Crawl
    payload = {
        "website_url": "https://example.com/",
        "workspace_id": 1
    }
    response = client.post(f"{settings.API_V1_STR}/crawl", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "crawl_id" in data
    crawl_id = data["crawl_id"]

    # Verify CrawlJob was created
    job = api_db.query(CrawlJob).filter(CrawlJob.id == crawl_id).first()
    assert job is not None
    assert job.status == "queued"

    # 2. Get Status
    status_response = client.get(f"{settings.API_V1_STR}/crawl/status/{crawl_id}")
    assert status_response.status_code == 200
    status_data = status_response.json()
    assert status_data["crawl_id"] == crawl_id
    assert status_data["status"] == "queued"
    assert status_data["pages_crawled"] == 0

    # Let's mock a completed state
    job.status = "completed"
    job.pages_crawled = 5
    job.percentage = 100.0
    api_db.commit()

    # Create dummy parsed pages for the crawl
    p1 = Page(
        website_id=1,
        url="https://example.com/",
        status_code=200,
        meta_title="Example Home",
        meta_description="Sample desc",
        h1_header="Welcome",
        h2_headers=["Heading 2"],
        word_count=400,
        is_indexable=True,
    )
    api_db.add(p1)
    api_db.flush()

    img = PageImage(page_id=p1.id, url="https://example.com/logo.png", alt_text="Logo")
    ext = PageExternalLink(page_id=p1.id, url="https://github.com", anchor_text="GitHub")
    schema = SchemaMarkup(page_id=p1.id, schema_type="Organization", json_data={"@type": "Organization", "name": "Ex"})
    api_db.add(img)
    api_db.add(ext)
    api_db.add(schema)
    api_db.commit()

    # Get results
    results_response = client.get(f"{settings.API_V1_STR}/crawl/results/{crawl_id}")
    assert results_response.status_code == 200
    results_data = results_response.json()
    assert results_data["crawl_id"] == crawl_id
    assert results_data["status"] == "completed"
    assert len(results_data["results"]) == 1

    page_result = results_data["results"][0]
    assert page_result["url"] == "https://example.com/"
    assert page_result["meta_title"] == "Example Home"
    assert page_result["h2s"] == ["Heading 2"]
    assert len(page_result["images"]) == 1
    assert page_result["images"][0]["alt_text"] == "Logo"
    assert len(page_result["external_links"]) == 1
    assert page_result["external_links"][0]["url"] == "https://github.com"
    assert "Organization" in page_result["schema_types"]
