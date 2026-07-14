import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.database.metadata  # noqa: F401
from backend.database.session import Base
from backend.models.keyword import Keyword, SERPRanking, WebsiteKeyword
from backend.models.page import Page
from backend.models.website import Website
from backend.models.workspace import Workspace
from backend.recommendations.rules.cannibalization import CannibalizationRule
from backend.recommendations.rules.duplicate_metadata import DuplicateMetadataRule
from backend.recommendations.rules.internal_links import InternalLinksRule
from backend.recommendations.rules.keyword_opportunities import KeywordOpportunitiesRule
from backend.recommendations.rules.low_ctr import LowCTRRule
from backend.recommendations.rules.missing_metadata import MissingMetadataRule
from backend.recommendations.rules.outdated_content import OutdatedContentRule
from backend.recommendations.rules.technical_seo import TechnicalSEORule
from backend.recommendations.rules.thin_content import ThinContentRule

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
        workspace = Workspace(id=1, name="Test Rules Workspace")
        db.add(workspace)
        db.commit()

        website = Website(
            id=1,
            workspace_id=1,
            domain="zuga.com",
            name="Zuga",
            is_active=True,
        )
        db.add(website)
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def test_keyword_opportunities_rule(db):
    # Seed keyword at pos 12, impressions = 500
    kw = Keyword(id=1, keyword="yoga lesson online")
    db.add(kw)
    db.commit()

    wk = WebsiteKeyword(
        website_id=1, keyword_id=1, ranking=12, impressions=500, clicks=10, ctr=2.0
    )
    db.add(wk)
    db.commit()

    rule = KeywordOpportunitiesRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "yoga lesson online" in recs[0].title
    assert recs[0].difficulty == "Medium"
    assert recs[0].roi_score > 0


def test_low_ctr_rule(db):
    # Seed pos 3 (expected CTR > 10.0%), actual CTR = 1.5%
    kw = Keyword(id=2, keyword="yoga for beginners")
    db.add(kw)
    db.commit()

    wk = WebsiteKeyword(
        website_id=1, keyword_id=2, ranking=3, impressions=200, clicks=3, ctr=1.5
    )
    db.add(wk)
    db.commit()

    rule = LowCTRRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "yoga for beginners" in recs[0].title
    assert recs[0].difficulty == "Easy"


def test_thin_content_rule(db):
    # Page with 150 words
    page = Page(
        website_id=1,
        url="https://zuga.com/thin",
        word_count=150,
        is_indexable=True,
        status_code=200,
    )
    db.add(page)
    db.commit()

    rule = ThinContentRule(threshold=500)
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "thin" in recs[0].title


def test_missing_metadata_rule(db):
    # Page missing title and H1
    page = Page(
        website_id=1,
        url="https://zuga.com/missing",
        meta_title="",
        meta_description="Desc",
        h1_header="",
        is_indexable=True,
        status_code=200,
    )
    db.add(page)
    db.commit()

    rule = MissingMetadataRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "missing" in recs[0].title


def test_duplicate_metadata_rule(db):
    # Two pages with identical titles
    page1 = Page(
        website_id=1,
        url="https://zuga.com/p1",
        meta_title="Same Title",
        is_indexable=True,
        status_code=200,
    )
    page2 = Page(
        website_id=1,
        url="https://zuga.com/p2",
        meta_title="Same Title",
        is_indexable=True,
        status_code=200,
    )
    db.add_all([page1, page2])
    db.commit()

    rule = DuplicateMetadataRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) > 0
    assert any("duplicate search title" in r.title for r in recs)


def test_internal_links_rule(db):
    # Page with 1 incoming link (threshold 3)
    page = Page(
        website_id=1,
        url="https://zuga.com/low",
        inlinks_count=1,
        is_indexable=True,
        status_code=200,
    )
    db.add(page)
    db.commit()

    rule = InternalLinksRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "isolated" in recs[0].title


def test_outdated_content_rule(db):
    # Page with last_modified older than 12 months
    page = Page(
        website_id=1,
        url="https://zuga.com/old",
        last_modified="2024-01-01",
        is_indexable=True,
        status_code=200,
    )
    db.add(page)
    db.commit()

    rule = OutdatedContentRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "outdated" in recs[0].title


def test_cannibalization_rule(db):
    import datetime

    # Keyword ranking on two different URLs
    kw = Keyword(id=3, keyword="shared query")
    db.add(kw)
    db.commit()

    serp1 = SERPRanking(
        website_id=1,
        keyword_id=3,
        url="https://zuga.com/a",
        rank=5,
        recorded_at=datetime.datetime.utcnow(),
    )
    serp2 = SERPRanking(
        website_id=1,
        keyword_id=3,
        url="https://zuga.com/b",
        rank=8,
        recorded_at=datetime.datetime.utcnow(),
    )
    db.add_all([serp1, serp2])
    db.commit()

    rule = CannibalizationRule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 1
    assert "shared query" in recs[0].title


def test_technical_seo_rule(db):
    # Page returning 404
    page1 = Page(website_id=1, url="https://zuga.com/404", status_code=404)
    # Page indexable but missing canonical
    page2 = Page(
        website_id=1,
        url="https://zuga.com/nocan",
        is_indexable=True,
        status_code=200,
        canonical_url="",
    )
    db.add_all([page1, page2])
    db.commit()

    rule = TechnicalSEORule()
    recs = rule.run(db, website_id=1)
    assert len(recs) == 2
