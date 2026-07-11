import os
from datetime import datetime, timedelta
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.database.session import Base, get_db
# Import metadata to ensure all models are fully registered on Base.metadata
import backend.database.metadata

from backend.models.workspace import Workspace
from backend.models.website import Website
from backend.models.page import Page, InternalLink, SchemaMarkup
from backend.models.keyword import Keyword, WebsiteKeyword, SERPRanking
from backend.models.backlink import BacklinkOpportunity
from backend.models.recommendation import Recommendation, Article
from backend.recommendations.engine import RecommendationEngine
from backend.recommendations.schemas import ScoringWeights

# Setup SQLite in-memory DB for tests with StaticPool to share connection across sessions
TEST_DB_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(name="db_session", scope="module")
def db_session_fixture():
    # Create all tables in the test database
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(name="client", scope="module")
def client_fixture(db_session):
    # Override get_db dependency
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_recommendation_engine_and_api(db_session, client):
    # 1. Seed necessary workspace and website metadata with explicit IDs
    workspace = Workspace(id=1, name="Test Gym Workspace")
    db_session.add(workspace)
    db_session.commit()

    website = Website(
        id=1,
        workspace_id=1,
        domain="zugafitness.com",
        name="Zuga Fitness",
        is_active=True
    )
    db_session.add(website)
    db_session.commit()

    # 2. Seed Pages to trigger Technical SEO, Schema, and Internal Linking rules
    # Page A: Missing H1, missing meta description, no FAQ schema
    page_a = Page(
        id=1,
        website_id=1,
        url="https://zugafitness.com/missing-all",
        status_code=200,
        h1_header="",
        meta_description="",
        word_count=150,
        is_indexable=True
    )
    # Page B: Has H1 and Meta, but under-linked internally (< 3 internal links)
    page_b = Page(
        id=2,
        website_id=1,
        url="https://zugafitness.com/low-links",
        status_code=200,
        h1_header="Low Internal Links Page",
        meta_description="A page that has very few incoming internal links.",
        word_count=500,
        is_indexable=True
    )
    db_session.add_all([page_a, page_b])
    db_session.commit()

    # 3. Seed Keywords & WebsiteKeywords
    # Keyword 1: Position 8-20 with high impressions -> Update Content
    kw_pos_12 = Keyword(id=1, keyword="online yoga trainer", search_volume=2000, difficulty=45.0, intent="commercial")
    db_session.add(kw_pos_12)
    db_session.commit()

    wk_pos_12 = WebsiteKeyword(
        id=1,
        website_id=1,
        keyword_id=1,
        ranking=12,
        clicks=40,
        impressions=1500,
        ctr=2.6
    )

    # Keyword 2: Low CTR on page 1 -> Rewrite Title & Meta Description
    kw_low_ctr = Keyword(id=2, keyword="corporate wellness packages", search_volume=1000, difficulty=50.0, intent="transactional")
    db_session.add(kw_low_ctr)
    db_session.commit()

    wk_low_ctr = WebsiteKeyword(
        id=2,
        website_id=1,
        keyword_id=2,
        ranking=3,  # page 1
        clicks=5,
        impressions=800,
        ctr=0.6  # < 2.0%
    )

    # Keyword 3: Competitor keyword content gap
    kw_gap = Keyword(id=3, keyword="best yoga mats for joint pain", search_volume=1200, difficulty=35.0, intent="informational")
    db_session.add(kw_gap)
    db_session.commit()

    wk_gap = WebsiteKeyword(
        id=3,
        website_id=1,
        keyword_id=3,
        ranking=45,  # high ranking/not visible
        clicks=0,
        impressions=10,
        ctr=0.0
    )

    db_session.add_all([wk_pos_12, wk_low_ctr, wk_gap])
    db_session.commit()

    # 4. Seed SERPRanking to trigger Keyword Cannibalization (Multiple URLs for same keyword)
    serp1 = SERPRanking(
        id=1,
        website_id=1,
        keyword_id=2,
        rank=3,
        url="https://zugafitness.com/corporate-packages",
        search_engine="google",
        recorded_at=datetime.utcnow()
    )
    serp2 = SERPRanking(
        id=2,
        website_id=1,
        keyword_id=2,
        rank=9,
        url="https://zugafitness.com/wellness-benefits",
        search_engine="google",
        recorded_at=datetime.utcnow()
    )
    db_session.add_all([serp1, serp2])
    db_session.commit()

    # 5. Seed old Article to trigger Freshness (older than 12 months)
    old_date = datetime.utcnow() - timedelta(days=400)
    old_article = Article(
        id=1,
        website_id=1,
        title="10 Simple Yoga Poses",
        slug="simple-yoga-poses",
        status="PUBLISHED",
        created_at=old_date,
        updated_at=old_date
    )
    db_session.add(old_article)
    db_session.commit()

    # 6. Seed BacklinkOpportunity
    backlink_opp = BacklinkOpportunity(
        id=1,
        website_id=1,
        source_url="https://wellnesshub.com/yoga-trends",
        source_domain="wellnesshub.com",
        domain_authority=65,
        status="OPPORTUNITY"
    )
    db_session.add(backlink_opp)
    db_session.commit()

    # Execute Recommendation Engine directly and test scoring
    engine_inst = RecommendationEngine()
    recs = engine_inst.generate_recommendations(db_session, 1, persist=True)

    # Check that recommendations were successfully generated and ranked
    assert len(recs) > 0
    categories_generated = {r.category for r in recs}
    assert "Content" in categories_generated
    assert "Technical SEO" in categories_generated
    assert "Internal Linking" in categories_generated
    assert "Keyword Optimization" in categories_generated
    assert "CTR Optimization" in categories_generated
    assert "Schema" in categories_generated
    assert "Backlinks" in categories_generated
    assert "Competitor Gap" in categories_generated

    # Check priority sorting (roi_score is in descending order)
    roi_scores = [r.roi_score for r in recs]
    assert roi_scores == sorted(roi_scores, reverse=True)

    # 7. Test FastAPI Route: generate
    response = client.post(
        "/api/v1/recommendations/generate",
        json={"website_id": 1}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data[0]["roi_score"] >= data[-1]["roi_score"]

    # 8. Test FastAPI Route: list
    list_response = client.get("/api/v1/recommendations?website_id=1")
    assert list_response.status_code == 200
    list_data = list_response.json()
    assert len(list_data) > 0
    first_item = list_data[0]
    assert "id" in first_item
    assert "title" in first_item
    assert "roi_score" in first_item
    assert "status" in first_item

    # Test filtering by category
    filter_response = client.get("/api/v1/recommendations?website_id=1&category=Technical SEO")
    assert filter_response.status_code == 200
    filter_data = filter_response.json()
    for item in filter_data:
        assert item["category"] == "Technical SEO"

    # 9. Test FastAPI Route: get single recommendation by id
    rec_id = first_item["id"]
    get_response = client.get(f"/api/v1/recommendations/{rec_id}")
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data["id"] == rec_id
    assert get_data["title"] == first_item["title"]

    # Test get non-existent id
    get_not_found = client.get("/api/v1/recommendations/99999")
    assert get_not_found.status_code == 404
