# 🗃️ Zuga Mission Control: Database Architecture Documentation

This document outlines the database design, entity-relationship model, and scale optimization strategies for **Zuga Mission Control**—an AI-first SEO Operating System designed for Zuga Fitness.

---

## 📐 Design Philosophy & Key scale Principles

To reliably handle **millions of records** (such as daily search console logs, crawl records, and historical search engine result page (SERP) rankings), the database architecture has been designed around the following principles:

1. **BigInteger Keys (`BIGINT`)**: Standard 32-bit integers top out at 2.1 billion rows. For highly transactional tables (`serp_rankings`, `gsc_data`, `ga_data`, `internal_links`), we use 64-bit `BIGINT` primary keys and foreign keys to prevent ID exhaustion.
2. **Workspace-Based Multi-Tenancy**: Built for SaaS from day one. A **Workspace** is the top-level billing and governance tenant. A workspace can manage multiple **Websites**, and multiple **Users** can belong to a workspace through the `workspace_users` association table.
3. **Master Keyword Deduplication**: To avoid storing duplicate strings and global metrics (difficulty, search volume) millions of times, keyword strings are normalized into a global master `keywords` table. Individual websites track keywords via the `website_keywords` association table, reducing storage space and crawl duplication significantly.
4. **PostgreSQL JSONB with GIN Indexes**: Flexible, AI-generated structures (such as structured data schemas in `schema_markups` and rich widgets in `reports`) are stored as PostgreSQL native `JSONB` with support for GIN indexes. This guarantees rapid schema-agnostic querying while utilizing SQLAlchemy-safe generic `JSON` fallbacks for local SQLite-based testing.
5. **Index-Friendly Columns**: Strict boundaries on variable character lengths (e.g. URLs limited to 2048, domains to 255) to optimize indexing speeds and B-Tree structure depth.
6. **Strict Referential Integrity & Cascades**: Every relation uses explicit foreign key constraints. We configure `ondelete="CASCADE"` for rapid tenant cleanups (dropping a Website automatically cleans up all associated pages, rankings, backlinks, recommendations, etc.) and `ondelete="SET NULL"` for soft-disassociating authors or cluster assignments.

---

## 📊 Entity-Relationship (ER) Diagram

The following Mermaid diagram maps the comprehensive schema of the 18 core entities and association tables:

```mermaid
erDiagram
    WORKSPACE ||--o{ WEBSITE : "manages"
    WORKSPACE_USER }|--|| WORKSPACE : "belongs"
    WORKSPACE_USER }|--|| USER : "belongs"

    WEBSITE ||--o{ PAGE : "has"
    WEBSITE ||--o{ COMPETITOR : "tracks"
    WEBSITE ||--o{ KEYWORD_CLUSTER : "has"
    WEBSITE ||--o{ WEBSITE_KEYWORD : "tracks"
    WEBSITE ||--o{ SERP_RANKING : "records"
    WEBSITE ||--o{ BACKLINK_OPPORTUNITY : "has"
    WEBSITE ||--o{ ARTICLE : "contains"
    WEBSITE ||--o{ RECOMMENDATION : "gets"
    WEBSITE ||--o{ TASK : "manages"
    WEBSITE ||--o{ REPORT : "generates"
    WEBSITE ||--o{ GSC_DATA : "has"
    WEBSITE ||--o{ GA_DATA : "has"
    WEBSITE ||--o{ INTERNAL_LINK : "contains"

    USER ||--o{ WORKSPACE_USER : "is member"
    USER ||--o{ TASK : "assigned to"
    USER ||--o{ ARTICLE : "writes"
    USER ||--o{ REPORT : "creates"

    COMPETITOR ||--o{ COMPETITOR_PAGE : "has"

    KEYWORD ||--o{ WEBSITE_KEYWORD : "linked to"
    KEYWORD ||--o{ SERP_RANKING : "ranked on"
    KEYWORD ||--o{ GSC_DATA : "queries"
    KEYWORD ||--o{ ARTICLE : "targets"

    KEYWORD_CLUSTER ||--o{ WEBSITE_KEYWORD : "groups"

    PAGE ||--|| SCHEMA_MARKUP : "has"
    PAGE ||--o{ BACKLINK : "receives"
    PAGE ||--o{ BACKLINK_OPPORTUNITY : "targets suggestion"
    PAGE ||--o{ RECOMMENDATION : "linked to"
    PAGE ||--o{ GSC_DATA : "has metrics"
    PAGE ||--o{ GA_DATA : "has metrics"
    PAGE ||--o{ INTERNAL_LINK : "source"
    PAGE ||--o{ INTERNAL_LINK : "target"
```

---

## 🗄️ Detailed Table Definitions

### 1. Multi-Tenancy & User Management

#### `workspaces`
Groups websites and users into SaaS billing & administrative units.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`name`**: `VARCHAR(100)`, Not Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `users`
Represents client editors, admins, or SEO specialists.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`email`**: `VARCHAR(255)`, Not Null, Unique, Indexed.
* **`hashed_password`**: `VARCHAR(255)`, Not Null.
* **`first_name`** / **`last_name`**: `VARCHAR(100)`, Null.
* **`is_active`** / **`is_superuser`**: `BOOLEAN`, Not Null (default `True`/`False`).
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `workspace_users`
Association table mapping many-to-many relationships between users and workspaces.
* **`workspace_id`**: `BIGINT`, Foreign Key (`workspaces.id`, `ondelete="CASCADE"`), Primary Key.
* **`user_id`**: `BIGINT`, Foreign Key (`users.id`, `ondelete="CASCADE"`), Primary Key.

---

### 2. Website & Competitor Configuration

#### `websites`
The primary operational node managed within a Workspace (e.g. `zugafitness.com`).
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`workspace_id`**: `BIGINT`, Foreign Key (`workspaces.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`domain`**: `VARCHAR(255)`, Not Null, Unique, Indexed.
* **`name`**: `VARCHAR(100)`, Not Null.
* **`is_active`**: `BOOLEAN`, Not Null (default `True`).
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `competitors`
Tracked fitness competitor domains (e.g. `peloton.com`).
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`domain`**: `VARCHAR(255)`, Not Null, Indexed.
* **`name`**: `VARCHAR(100)`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `competitor_pages`
Monitored URLs from competitor sites to parse semantic shift and layout structures.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`competitor_id`**: `BIGINT`, Foreign Key (`competitors.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`url`**: `VARCHAR(2048)`, Not Null, Indexed.
* **`meta_title`**: `VARCHAR(512)`, Null.
* **`meta_description`**: `VARCHAR(1024)`, Null.
* **`estimated_traffic`**: `INTEGER`, Not Null (default 0).
* **`last_scraped_at`**: `TIMESTAMP`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

---

### 3. Master Keyword & Clustering Architecture

#### `keywords`
The global shared keyword master table. Prevents duplicate string allocations.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`keyword`**: `VARCHAR(255)`, Not Null, Unique, Indexed.
* **`search_volume`**: `INTEGER`, Not Null, Indexed (default 0).
* **`difficulty`**: `FLOAT`, Not Null, Indexed (default 0.0).
* **`intent`**: `VARCHAR(50)`, Null, Indexed.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `keyword_clusters`
SaaS tenant keyword taxonomy structures to map semantic intent clusters.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`name`**: `VARCHAR(100)`, Not Null.
* **`description`**: `VARCHAR(512)`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `website_keywords`
Associates global keywords with individual tenant websites and custom semantic clusters.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`keyword_id`**: `BIGINT`, Foreign Key (`keywords.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`cluster_id`**: `BIGINT`, Foreign Key (`keyword_clusters.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`ranking`**: `INTEGER`, Null, Indexed.
* **`clicks`**: `INTEGER`, Not Null (default 0).
* **`impressions`**: `INTEGER`, Not Null (default 0).
* **`ctr`**: `FLOAT`, Not Null (default 0.0).
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `serp_rankings`
Tracks the historical ranking changes of keywords over time for trend reports.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`keyword_id`**: `BIGINT`, Foreign Key (`keywords.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`rank`**: `INTEGER`, Not Null, Indexed.
* **`url`**: `VARCHAR(2048)`, Null.
* **`search_engine`**: `VARCHAR(50)`, Not Null (default `"google"`).
* **`recorded_at`**: `TIMESTAMP`, Not Null, Indexed.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

---

### 4. Page Discovery & On-Page Markups

#### `pages`
The crawl map of all pages belonging to tracked tenant websites.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`url`**: `VARCHAR(2048)`, Not Null, Indexed.
* **`status_code`**: `INTEGER`, Null.
* **`meta_title`**: `VARCHAR(512)`, Null.
* **`meta_description`**: `VARCHAR(1024)`, Null.
* **`h1_header`**: `VARCHAR(512)`, Null.
* **`word_count`**: `INTEGER`, Not Null (default 0).
* **`is_indexable`**: `BOOLEAN`, Not Null (default `True`).
* **`last_crawled_at`**: `TIMESTAMP`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `internal_links`
The topological map of links connecting tracked tenant website pages.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`source_page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`target_page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`anchor_text`**: `VARCHAR(512)`, Null.
* **`is_nofollow`**: `BOOLEAN`, Not Null (default `False`).
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `schema_markups`
Structured JSON-LD schemas mapped to specific pages (Stored as JSONB for rapid structural search).
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="CASCADE"`), Not Null, Unique, Indexed.
* **`schema_type`**: `VARCHAR(100)`, Not Null, Indexed (e.g. `'Article'`, `'FAQPage'`).
* **`json_data`**: `JSONB`, Not Null (with SQLite generic fallback).
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

---

### 5. Backlinks & Opportunity Outreach

#### `backlinks`
Crawled external backlink resources pointing into our website's pages.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`source_url`**: `VARCHAR(2048)`, Not Null, Indexed.
* **`source_domain`**: `VARCHAR(255)`, Not Null, Indexed.
* **`anchor_text`**: `VARCHAR(512)`, Null.
* **`target_url`**: `VARCHAR(2048)`, Not Null.
* **`is_nofollow`**: `BOOLEAN`, Not Null (default `False`).
* **`domain_authority`**: `INTEGER`, Not Null, Indexed.
* **`page_authority`**: `INTEGER`, Not Null.
* **`last_seen_at`**: `TIMESTAMP`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `backlink_opportunities`
AI-evaluated potential backlink outreach sources.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`source_url`**: `VARCHAR(2048)`, Not Null.
* **`source_domain`**: `VARCHAR(255)`, Not Null, Indexed.
* **`anchor_text_suggestion`**: `VARCHAR(512)`, Null.
* **`target_page_suggestion_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`domain_authority`**: `INTEGER`, Not Null, Indexed.
* **`contact_email`**: `VARCHAR(255)`, Null.
* **`status`**: `VARCHAR(50)`, Not Null, Indexed (default `'OPPORTUNITY'`).
* **`notes`**: `TEXT`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

---

### 6. Recommendations, Articles & Tasks (Workflow)

#### `recommendations`
AI priority actions scored and ranked to show on the executive priority feed.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`title`**: `VARCHAR(255)`, Not Null.
* **`description`**: `TEXT`, Not Null.
* **`category`**: `VARCHAR(50)`, Not Null, Indexed (e.g. `'content'`, `'technical'`).
* **`impact`**: `VARCHAR(20)`, Not Null.
* **`roi_score`**: `INTEGER`, Not Null, Indexed (representing AI Priority ROI, default 0).
* **`status`**: `VARCHAR(20)`, Not Null, Indexed (default `'PENDING'`).
* **`action_url`**: `VARCHAR(512)`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `tasks`
Assigned tasks created from recommendations or client-specific task lists.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`recommendation_id`**: `BIGINT`, Foreign Key (`recommendations.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`assigned_to_id`**: `BIGINT`, Foreign Key (`users.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`title`**: `VARCHAR(255)`, Not Null.
* **`description`**: `TEXT`, Null.
* **`status`**: `VARCHAR(50)`, Not Null, Indexed (default `'TODO'`).
* **`priority`**: `VARCHAR(20)`, Not Null, Indexed (default `'MEDIUM'`).
* **`due_at`**: `TIMESTAMP`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `articles`
AI-generated content drafts targeting specific keywords to drive organic search traffic.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`author_id`**: `BIGINT`, Foreign Key (`users.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`target_keyword_id`**: `BIGINT`, Foreign Key (`keywords.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`title`**: `VARCHAR(255)`, Not Null.
* **`content`**: `TEXT`, Null.
* **`slug`**: `VARCHAR(255)`, Not Null, Indexed.
* **`status`**: `VARCHAR(50)`, Not Null, Indexed (default `'DRAFT'`).
* **`published_at`**: `TIMESTAMP`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

---

### 7. Google Integration Data & Executive Reports

#### `gsc_data`
Daily Google Search Console performance data segmented by date, page, and keyword.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="CASCADE"`), Null, Indexed.
* **`keyword_id`**: `BIGINT`, Foreign Key (`keywords.id`, `ondelete="CASCADE"`), Null, Indexed.
* **`date`**: `DATE`, Not Null, Indexed.
* **`clicks`**: `INTEGER`, Not Null (default 0).
* **`impressions`**: `INTEGER`, Not Null (default 0).
* **`ctr`**: `FLOAT`, Not Null (default 0.0).
* **`position`**: `FLOAT`, Not Null (default 0.0).
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `ga_data`
Daily page-level Google Analytics metrics.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`page_id`**: `BIGINT`, Foreign Key (`pages.id`, `ondelete="CASCADE"`), Null, Indexed.
* **`date`**: `DATE`, Not Null, Indexed.
* **`sessions`**: `INTEGER`, Not Null (default 0).
* **`pageviews`**: `INTEGER`, Not Null (default 0).
* **`bounce_rate`**: `FLOAT`, Not Null (default 0.0).
* **`conversions`**: `INTEGER`, Not Null (default 0).
* **`revenue`**: `NUMERIC(12, 2)`, Not Null (default `0.00`).
* **`source`** / **`medium`**: `VARCHAR(100)`, Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

#### `reports`
Stored executive performance reviews and system-generated reports.
* **`id`**: `BIGINT`, Primary Key, Auto-increment.
* **`website_id`**: `BIGINT`, Foreign Key (`websites.id`, `ondelete="CASCADE"`), Not Null, Indexed.
* **`created_by_id`**: `BIGINT`, Foreign Key (`users.id`, `ondelete="SET NULL"`), Null, Indexed.
* **`title`**: `VARCHAR(255)`, Not Null.
* **`report_type`**: `VARCHAR(50)`, Not Null, Indexed (e.g. `'WEEKLY'`).
* **`data`**: `JSONB`, Not Null (with SQLite generic fallback).
* **`generated_at`**: `TIMESTAMP`, Not Null.
* **`created_at`** / **`updated_at`**: `TIMESTAMP`, Not Null.

---

## 🚀 Optimization & Scale Strategies

To guarantee millisecond-level query performance even as tables grow past **10M+ rows**, we employ:

1. **Composite Indexes**:
   - For `gsc_data` queries segmenting performance: Index on `(website_id, date)` and `(page_id, date)`.
   - For `ga_data` queries analyzing page traffic: Index on `(website_id, date)` and `(page_id, date)`.
   - For link-graph crawls: Index on `(source_page_id, target_page_id)` in the `internal_links` table.
2. **PostgreSQL JSONB GIN Indexing**:
   - High-throughput flexible JSON fields like `schema_markups.json_data` can be configured with GIN indexes (`CREATE INDEX ON schema_markups USING gin (json_data);`) to allow matching sub-properties (e.g. searching schemas by item properties) in sub-millisecond times.
3. **Master Keyword Normalization**:
   - By mapping keywords to global records, a single daily update of search volume or difficulty propagates instantly across all website keywords. This eliminates duplicate writes and reduces the master index size of tracked keywords by up to **90%** depending on domain niche overlap.
4. **Range Partitioning Preparation**:
   - Daily transactional databases like `serp_rankings`, `gsc_data`, and `ga_data` can be converted into date-partitioned tables in the future. The design utilizes standard B-tree indexing on `(website_id, date)` with explicit auto-incrementing BigInteger columns, keeping partitions highly maintainable.
