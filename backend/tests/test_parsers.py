import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.database.metadata  # noqa: F401
from backend.database.session import Base
from backend.models.page import Page
from backend.models.keyword import Keyword, WebsiteKeyword, SERPRanking
from backend.models.search_console import GSCData
from backend.models.website import Website
from backend.models.workspace import Workspace
from backend.services.parsers import parse_gsc_csv, parse_crawl_csv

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
        workspace = Workspace(id=1, name="Test Parser Workspace")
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


def test_parse_gsc_csv_success(db):
    csv_data = """Query,Page,Clicks,Impressions,CTR,Position
online yoga training,https://example.com/yoga-training,50,1500,3.33%,12.5
corporate yoga classes,https://example.com/corporate,15,800,1.88%,4.2
"""
    count = parse_gsc_csv(csv_data, db, website_id=1)
    assert count == 2

    # Verify GSCData rows
    gsc_rows = db.query(GSCData).filter(GSCData.website_id == 1).all()
    assert len(gsc_rows) == 2
    assert gsc_rows[0].clicks == 50
    assert gsc_rows[0].impressions == 1500
    assert gsc_rows[0].ctr == 3.33
    assert gsc_rows[0].position == 12.5

    # Verify Keyword & WebsiteKeyword rows
    k1 = db.query(Keyword).filter(Keyword.keyword == "online yoga training").first()
    assert k1 is not None
    wk1 = db.query(WebsiteKeyword).filter(WebsiteKeyword.keyword_id == k1.id).first()
    assert wk1.ranking == 12  # rounded 12.5 in python round-to-even is 12
    assert wk1.clicks == 50
    assert wk1.impressions == 1500


def test_parse_crawl_csv_screaming_frog_success(db):
    csv_data = """Address,Status Code,Title 1,Meta Description 1,H1-1,Word Count,Indexability,Canonical Link Element,Inlinks,Outlinks,Last Modified,Response Time
https://example.com/,200,Home - Example,Welcome to our home page,Header 1,600,Indexable,https://example.com/,12,8,2026-01-15,0.25
https://example.com/about,404,About,Not Found,,0,Non-Indexable,,0,0,,0.45
"""
    count = parse_crawl_csv(csv_data, db, website_id=1)
    assert count == 2

    p1 = db.query(Page).filter(Page.url == "https://example.com/").first()
    assert p1 is not None
    assert p1.status_code == 200
    assert p1.meta_title == "Home - Example"
    assert p1.meta_description == "Welcome to our home page"
    assert p1.h1_header == "Header 1"
    assert p1.word_count == 600
    assert p1.is_indexable is True
    assert p1.canonical_url == "https://example.com/"
    assert p1.inlinks_count == 12
    assert p1.outlinks_count == 8
    assert p1.last_modified == "2026-01-15"
    assert p1.response_time == 0.25

    p2 = db.query(Page).filter(Page.url == "https://example.com/about").first()
    assert p2 is not None
    assert p2.status_code == 404
    assert p2.is_indexable is False
    assert p2.inlinks_count == 0
