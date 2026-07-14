import asyncio
import json
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from bs4 import BeautifulSoup

from backend.database.session import Base
from backend.models.page import (
    CrawlJob,
    InternalLink,
    Page,
    PageExternalLink,
    PageImage,
    SchemaMarkup,
)
from backend.models.recommendation import Recommendation
from backend.models.website import Website
from backend.models.workspace import Workspace
from backend.crawlers.crawler import AsyncWebsiteCrawler
from backend.recommendations.rules.crawl_issues import CrawlIssuesRule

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
        workspace = Workspace(id=1, name="Test Crawler Workspace")
        db.add(workspace)
        db.commit()

        website = Website(
            id=1,
            workspace_id=1,
            domain="zugafitness.com",
            name="Zuga Fitness",
            is_active=True,
        )
        db.add(website)
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


def test_url_normalization_and_internal_checks():
    """Validates root domain extraction, normalization, and internal vs external URL checks."""
    crawler = AsyncWebsiteCrawler(
        website_id=1,
        crawl_job_id=1,
        start_url="https://zugafitness.com/",
    )

    # 1. Root domain extraction
    assert crawler.root_domain == "zugafitness.com"

    # 2. Normalization
    assert crawler.normalize_url("/about", "https://zugafitness.com") == "https://zugafitness.com/about"
    assert crawler.normalize_url("https://zugafitness.com/pricing#section", "https://zugafitness.com") == "https://zugafitness.com/pricing"
    assert crawler.normalize_url("https://zugafitness.com/classes/", "https://zugafitness.com") == "https://zugafitness.com/classes"

    # 3. Internal checks
    assert crawler.is_internal("https://zugafitness.com/about") is True
    assert crawler.is_internal("https://blog.zugafitness.com/article") is True
    assert crawler.is_internal("https://external.com/home") is False


def test_save_page_data_and_topological_links(db):
    """Verifies parsing of BeautifulSoup page and persisting to models Page, Image, ExternalLink, Schema."""
    # 1. Setup mock page
    crawler = AsyncWebsiteCrawler(
        website_id=1,
        crawl_job_id=1,
        start_url="https://zugafitness.com/",
    )

    html_content = """
    <html>
        <head>
            <title>Zuga Online Yoga Classes</title>
            <meta name="description" content="Join our daily online yoga and pilates training programs.">
            <link rel="canonical" href="https://zugafitness.com/yoga-classes">
            <script type="application/ld+json">
                {
                    "@context": "https://schema.org",
                    "@type": "Product",
                    "name": "Yoga Membership"
                }
            </script>
        </head>
        <body>
            <h1>Ultimate Yoga Training</h1>
            <h2>Morning Sessions</h2>
            <h2>Evening Pilates</h2>
            <p>Welcome to our online coaching portal containing 450 words of expert tutorials...</p>
            <img src="/assets/yoga-pose.jpg" alt="Instructor in downward dog pose">
            <img src="/assets/blank-badge.png">
            <a href="/about-us">About Us</a>
            <a href="https://partner-brand.com/affiliate" rel="nofollow">Our Partner Brand</a>
        </body>
    </html>
    """

    soup = BeautifulSoup(html_content, "html.parser")

    # Run save_page_data
    # Note: save_page_data creates its own session using SessionLocal. To test, we can override SessionLocal
    # globally during test or let it write to the test.db or mock SessionLocal.
    # To keep it completely in-memory, we patch SessionLocal in the crawler module to use our TestingSessionLocal!
    import backend.crawlers.crawler as crawler_module
    old_session_local = crawler_module.SessionLocal
    crawler_module.SessionLocal = TestingSessionLocal

    try:
        page_db = asyncio.run(crawler.save_page_data(
            url="https://zugafitness.com/yoga-classes",
            status_code=200,
            response_time=0.15,
            last_modified="Wed, 15 Jan 2026 12:00:00 GMT",
            soup=soup
        ))

        # Assertions on Page
        assert page_db is not None
        assert page_db.meta_title == "Zuga Online Yoga Classes"
        assert page_db.meta_description == "Join our daily online yoga and pilates training programs."
        assert page_db.h1_header == "Ultimate Yoga Training"
        assert page_db.h2_headers == ["Morning Sessions", "Evening Pilates"]
        assert page_db.canonical_url == "https://zugafitness.com/yoga-classes"
        assert page_db.word_count > 0
        assert page_db.response_time == 0.15
        assert page_db.last_modified == "Wed, 15 Jan 2026 12:00:00 GMT"

        # Assertions on PageImages
        images = db.query(PageImage).filter(PageImage.page_id == page_db.id).all()
        assert len(images) == 2
        assert images[0].alt_text == "Instructor in downward dog pose"
        assert images[1].alt_text is None or images[1].alt_text == ""

        # Assertions on PageExternalLinks
        ext_links = db.query(PageExternalLink).filter(PageExternalLink.page_id == page_db.id).all()
        assert len(ext_links) == 1
        assert ext_links[0].url == "https://partner-brand.com/affiliate"

        # Assertions on SchemaMarkup
        schemas = db.query(SchemaMarkup).filter(SchemaMarkup.page_id == page_db.id).all()
        assert len(schemas) == 1
        assert schemas[0].schema_type == "Product"
        assert schemas[0].json_data["name"] == "Yoga Membership"

    finally:
        crawler_module.SessionLocal = old_session_local


def test_crawl_issues_rule_detection(db):
    """Ensures CrawlIssuesRule correctly flags image alt issues, missing schemas, and broken internal links."""
    # 1. Create mock crawled pages
    # Page 1: Active page, has 1 image with alt, 1 image missing alt, 0 schemas
    p1 = Page(
        website_id=1,
        url="https://zugafitness.com/",
        status_code=200,
        meta_title="Home",
        is_indexable=True,
    )
    db.add(p1)
    db.flush()

    img1 = PageImage(page_id=p1.id, url="https://zugafitness.com/img1.jpg", alt_text="Home yoga")
    img2 = PageImage(page_id=p1.id, url="https://zugafitness.com/img2.jpg", alt_text="")
    db.add(img1)
    db.add(img2)

    # Page 2: Broken page (status 404)
    p2 = Page(
        website_id=1,
        url="https://zugafitness.com/broken",
        status_code=404,
        is_indexable=True,
    )
    db.add(p2)
    db.flush()

    # Link from p1 to p2 (Broken internal link!)
    link = InternalLink(
        website_id=1,
        source_page_id=p1.id,
        target_page_id=p2.id,
        anchor_text="Click to broken page",
        is_nofollow=False,
    )
    db.add(link)
    db.commit()

    # Run the Rule
    rule = CrawlIssuesRule()
    recs = rule.run(db, website_id=1)

    # We expect:
    # 1. Missing alt text recommendation on p1
    # 2. Missing schema markup recommendation on p1
    # 3. Broken internal links recommendation on p1
    assert len(recs) == 3

    titles = [r.title for r in recs]
    assert any("missing image alt attributes" in t for t in titles)
    assert any("structured schema markup" in t for t in titles)
    assert any("broken internal links" in t for t in titles)
