import csv
import io
import re
from datetime import date
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from backend.models.keyword import Keyword, SERPRanking, WebsiteKeyword
from backend.models.page import Page
from backend.models.search_console import GSCData


def normalize_headers(headers: List[str]) -> Dict[str, str]:
    """
    Normalizes header names by stripping quotes, whitespace, converting to lower case,
    and removing any trailing characters or BOM.
    """
    header_map = {}
    for h in headers:
        clean = (
            h.strip().replace("\ufeff", "").replace('"', "").replace("'", "").lower()
        )
        header_map[clean] = h
    return header_map


def clean_number(val: str, default: Any = 0, is_float: bool = False) -> Any:
    """Safely converts string to integer or float, removing non-numeric characters like '%'."""
    if not val:
        return default
    cleaned = re.sub(r"[^\d.-]", "", val)
    if not cleaned:
        return default
    try:
        return float(cleaned) if is_float else int(float(cleaned))
    except ValueError:
        return default


def parse_gsc_csv(csv_content: str, session: Session, website_id: int) -> int:
    """
    Parses Google Search Console CSV content.
    Expects standard headers: Query, Page, Clicks, Impressions, CTR, Position.
    Populates Keyword, WebsiteKeyword, and GSCData.
    Returns the count of successfully parsed records.
    """
    f = io.StringIO(csv_content.strip())
    reader = csv.DictReader(f)
    if not reader.fieldnames:
        return 0

    header_map = normalize_headers(reader.fieldnames)

    query_col = next(
        (
            header_map[k]
            for k in ["query", "keyword", "search query"]
            if k in header_map
        ),
        None,
    )
    page_col = next(
        (
            header_map[k]
            for k in ["page", "url", "landing page", "address"]
            if k in header_map
        ),
        None,
    )
    clicks_col = next(
        (header_map[k] for k in ["clicks", "click"] if k in header_map), None
    )
    impressions_col = next(
        (
            header_map[k]
            for k in ["impressions", "impression", "imp"]
            if k in header_map
        ),
        None,
    )
    ctr_col = next(
        (header_map[k] for k in ["ctr", "click through rate"] if k in header_map), None
    )
    position_col = next(
        (
            header_map[k]
            for k in ["position", "pos", "average position"]
            if k in header_map
        ),
        None,
    )

    count = 0
    today = date.today()

    for row in reader:
        query_val = (
            row.get(query_col).strip() if query_col and row.get(query_col) else None
        )
        page_val = row.get(page_col).strip() if page_col and row.get(page_col) else None

        if not query_val and not page_val:
            continue

        clicks = clean_number(row.get(clicks_col, "0")) if clicks_col else 0
        impressions = (
            clean_number(row.get(impressions_col, "0")) if impressions_col else 0
        )
        ctr = clean_number(row.get(ctr_col, "0.0"), is_float=True) if ctr_col else 0.0
        if ctr_col and "%" in row.get(ctr_col, ""):
            pass
        elif ctr > 0.0 and ctr <= 1.0:
            ctr = ctr * 100.0

        position = (
            clean_number(row.get(position_col, "0.0"), is_float=True)
            if position_col
            else 0.0
        )

        # Retrieve or create Keyword
        kw_db = None
        if query_val:
            kw_db = session.query(Keyword).filter(Keyword.keyword == query_val).first()
            if not kw_db:
                kw_db = Keyword(
                    keyword=query_val,
                    search_volume=impressions,
                    difficulty=30.0,
                    intent="informational",
                )
                session.add(kw_db)
                session.flush()

        # Retrieve or create Page
        page_db = None
        if page_val:
            page_db = (
                session.query(Page)
                .filter(Page.website_id == website_id, Page.url == page_val)
                .first()
            )
            if not page_db:
                page_db = Page(
                    website_id=website_id,
                    url=page_val,
                    status_code=200,
                    is_indexable=True,
                )
                session.add(page_db)
                session.flush()

        # Update or create WebsiteKeyword
        if kw_db:
            wk_db = (
                session.query(WebsiteKeyword)
                .filter(
                    WebsiteKeyword.website_id == website_id,
                    WebsiteKeyword.keyword_id == kw_db.id,
                )
                .first()
            )
            if wk_db:
                wk_db.ranking = int(round(position)) if position > 0 else 99
                wk_db.clicks = clicks
                wk_db.impressions = impressions
                wk_db.ctr = ctr
            else:
                wk_db = WebsiteKeyword(
                    website_id=website_id,
                    keyword_id=kw_db.id,
                    ranking=int(round(position)) if position > 0 else 99,
                    clicks=clicks,
                    impressions=impressions,
                    ctr=ctr,
                )
                session.add(wk_db)

        # Create/Record GSCData daily metric row
        gsc_data_record = GSCData(
            website_id=website_id,
            page_id=page_db.id if page_db else None,
            keyword_id=kw_db.id if kw_db else None,
            date=today,
            clicks=clicks,
            impressions=impressions,
            ctr=ctr,
            position=position,
        )
        session.add(gsc_data_record)

        # Also insert a SERPRanking record so Cannibalization check can search SERP rankings
        if kw_db and page_val:
            serp_rec = SERPRanking(
                website_id=website_id,
                keyword_id=kw_db.id,
                rank=int(round(position)) if position > 0 else 99,
                url=page_val,
                search_engine="google",
                recorded_at=today,
            )
            session.add(serp_rec)

        count += 1

    session.commit()
    return count


def parse_crawl_csv(csv_content: str, session: Session, website_id: int) -> int:
    """
    Parses Website Crawl CSV content (Screaming Frog or Sitebulb exports).
    Tolerant of missing columns and normalizes header mappings.
    Populates/updates Page table and stores core crawler metrics.
    """
    f = io.StringIO(csv_content.strip())
    reader = csv.DictReader(f)
    if not reader.fieldnames:
        return 0

    header_map = normalize_headers(reader.fieldnames)

    url_variants = ["url", "address", "page", "uri"]
    status_variants = ["status code", "status", "status_code", "code"]
    title_variants = ["title", "title 1", "meta title", "page title"]
    desc_variants = [
        "meta description",
        "meta description 1",
        "description",
        "meta_description",
    ]
    h1_variants = ["h1", "h1-1", "h1 1", "h1_header", "h1 header"]
    word_variants = ["word count", "words", "word_count", "wc"]
    index_variants = ["indexability", "indexable", "is_indexable"]
    canonical_variants = [
        "canonical",
        "canonical link element",
        "canonical url",
        "canonical_url",
    ]
    inlink_variants = [
        "inlinks",
        "internal inlinks",
        "inbound links",
        "inlinks_count",
        "incoming links",
        "incoming internal links",
    ]
    outlink_variants = [
        "outlinks",
        "internal outlinks",
        "outbound links",
        "outlinks_count",
        "outgoing links",
    ]
    modified_variants = ["last modified", "modified date", "last_modified", "modified"]
    response_variants = ["response time", "load time", "response_time", "speed"]

    url_col = next((header_map[v] for v in url_variants if v in header_map), None)
    status_col = next((header_map[v] for v in status_variants if v in header_map), None)
    title_col = next((header_map[v] for v in title_variants if v in header_map), None)
    desc_col = next((header_map[v] for v in desc_variants if v in header_map), None)
    h1_col = next((header_map[v] for v in h1_variants if v in header_map), None)
    word_col = next((header_map[v] for v in word_variants if v in header_map), None)
    index_col = next((header_map[v] for v in index_variants if v in header_map), None)
    canonical_col = next(
        (header_map[v] for v in canonical_variants if v in header_map), None
    )
    inlink_col = next((header_map[v] for v in inlink_variants if v in header_map), None)
    outlink_col = next(
        (header_map[v] for v in outlink_variants if v in header_map), None
    )
    modified_col = next(
        (header_map[v] for v in modified_variants if v in header_map), None
    )
    response_col = next(
        (header_map[v] for v in response_variants if v in header_map), None
    )

    count = 0
    today = date.today()

    for row in reader:
        url_val = row.get(url_col).strip() if url_col and row.get(url_col) else None
        if not url_val:
            continue

        status_val = clean_number(row.get(status_col, "200")) if status_col else 200
        title_val = (
            row.get(title_col).strip() if title_col and row.get(title_col) else None
        )
        desc_val = row.get(desc_col).strip() if desc_col and row.get(desc_col) else None
        h1_val = row.get(h1_col).strip() if h1_col and row.get(h1_col) else None
        word_val = clean_number(row.get(word_col, "0")) if word_col else 0

        is_idx = True
        if index_col:
            idx_val = str(row.get(index_col)).strip().lower()
            if idx_val in ["noindex", "false", "non-indexable", "0"]:
                is_idx = False

        canonical_val = (
            row.get(canonical_col).strip()
            if canonical_col and row.get(canonical_col)
            else None
        )
        inlinks = clean_number(row.get(inlink_col, "0")) if inlink_col else 0
        outlinks = clean_number(row.get(outlink_col, "0")) if outlink_col else 0
        modified_val = (
            row.get(modified_col).strip()
            if modified_col and row.get(modified_col)
            else None
        )
        res_time = (
            clean_number(row.get(response_col, "0.0"), is_float=True)
            if response_col
            else 0.0
        )

        page_db = (
            session.query(Page)
            .filter(Page.website_id == website_id, Page.url == url_val)
            .first()
        )
        if page_db:
            page_db.status_code = status_val
            page_db.meta_title = title_val
            page_db.meta_description = desc_val
            page_db.h1_header = h1_val
            page_db.word_count = word_val
            page_db.is_indexable = is_idx
            page_db.canonical_url = canonical_val
            page_db.inlinks_count = inlinks
            page_db.outlinks_count = outlinks
            page_db.last_modified = modified_val
            page_db.response_time = res_time
            page_db.last_crawled_at = today
        else:
            page_db = Page(
                website_id=website_id,
                url=url_val,
                status_code=status_val,
                meta_title=title_val,
                meta_description=desc_val,
                h1_header=h1_val,
                word_count=word_val,
                is_indexable=is_idx,
                canonical_url=canonical_val,
                inlinks_count=inlinks,
                outlinks_count=outlinks,
                last_modified=modified_val,
                response_time=res_time,
                last_crawled_at=today,
            )
            session.add(page_db)

        count += 1

    session.commit()
    return count
