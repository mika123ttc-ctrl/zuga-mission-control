# Zuga Mission Control: Architecture Documentation

## 📐 System Architecture Overview

Zuga Mission Control is built upon the principles of **Clean Architecture** and **Domain-Driven Design (DDD)**. The system is designed to keep technical infrastructure (such as specific database engines, LLM providers, and crawlers) completely decoupled from core business and recommendation rules.

```text
    +---------------------------------------------------------+
    |                    FRONTEND (Next.js 15)                |
    |  - App Router / React Server Components                  |
    |  - TailwindCSS & Radix UI (Premium Action Feed)        |
    +---------------------------+-----------------------------+
                                |
                                | REST API / JSON
                                v
    +---------------------------------------------------------+
    |                    BACKEND (FastAPI API Layer)          |
    |  - Controllers / Routes (health, recommendations)       |
    |  - DTOs / Pydantic Request & Response schemas           |
    +---------------------------+-----------------------------+
                                |
                                v
    +---------------------------------------------------------+
    |                    CORE & LOGIC LAYER                  |
    |  - Core Models (Recommendation, Competitor, Keyword)    |
    |  - Configuration & Settings (Pydantic-Settings)         |
    |  - Decoupled Services (ROI Evaluation, Crawl Engine)    |
    +---------------------------+-----------------------------+
         |                      |                      |
         v                      v                      v
+------------------+  +------------------+  +-------------------+
|     DATABASE     |  |    CRAWLERS      |  |     AI ENGINE     |
| - SQLAlchemy ORM |  | - Search parsers |  | - LLM Connectors  |
| - Alembic        |  | - HTML scrapers  |  | - Context parsers |
+------------------+  +------------------+  +-------------------+
```

---

## 🗃️ Module Decoupling & Boundaries

To prevent the backend from turning into a monolith, we enforce strict domain boundaries. Each module in `backend/` has a single responsibility:

1. **`core/`:** System-wide static elements (configuration parsing, standard log formatters, security helper methods).
2. **`api/`:** HTTP entry points. Responsible solely for reading request parameters, calling services, and formatting JSON responses. No business or database logic.
3. **`database/`:** Schema definition, engine connection, session providers, and migrations setup.
4. **`models/`:** Shared declarative data layer models.
5. **`services/`:** Orchestration services that combine data fetching, external crawler triggers, and LLM evaluations.
6. **`ai/`:** LLM prompt template loaders, token counting, and interface drivers. Decoupled from core models.
7. **`crawlers/`:** External page fetchers and Google search scrapers.
8. **`recommendations/`:** Core engine evaluating the priority feed and updating statuses.
9. **`competitors/`:** Tracks competitor index drift and alerts on changes.
10. **`keywords/`:** Semantic keyword cluster groupings and traffic calculations.
11. **`backlinks/`:** Scrapes referring domains and evaluates broken out-link opportunities.

---

## 🧬 Database Schema Concept

Our relational schema is optimized for real-time recommendations, crawler scheduling, and historical audit logs.

### Key Entities

1. **`recommendations`**
   - Holds active and past SEO actionable tasks.
   - Core fields: `id`, `title`, `description`, `category`, `impact`, `roi_score`, `status` (`PENDING`, `COMPLETED`, `IGNORED`), `action_url`, `created_at`, `updated_at`.

2. **`keywords`**
   - Tracks keyword clusters targeted by Zuga or clients.
   - Core fields: `id`, `phrase`, `search_volume`, `difficulty`, `intent_type` (`INFORMATIONAL`, `TRANSACTIONAL`, `NAVIGATIONAL`), `current_rank`, `target_url`.

3. **`competitor_pages`**
   - Tracks rankings and changes of key fitness competitor sites.
   - Core fields: `id`, `domain`, `page_url`, `tracked_keywords` (JSON), `estimated_traffic`, `last_scraped_at`.

4. **`audit_logs`**
   - Tracks recommendations marked completed or dismissed by managers for reporting.

---

## 🔌 API Contract Spec (v1)

All API endpoints reside under `/api/v1` and communicate via JSON:

### 1. Health Monitoring
- **GET `/health`**
  - Response:
    ```json
    {
      "status": "healthy",
      "services": {
        "api": "healthy",
        "database": "healthy"
      }
    }
    ```

### 2. Recommendations Feed
- **GET `/recommendations`**
  - Query params: `category` (optional), `status` (default: `PENDING`), `min_roi` (optional)
  - Response:
    ```json
    {
      "recommendations": [
        {
          "id": 1,
          "title": "Optimize Corporate Yoga Page",
          "description": "Increase keyword density of 'workplace wellness benefits' to match competitor guidelines.",
          "category": "content",
          "impact": "HIGH",
          "roi_score": 92,
          "status": "PENDING"
        }
      ]
    }
    ```
- **PATCH `/recommendations/{id}`**
  - Body: `{"status": "COMPLETED"}` or `{"status": "IGNORED"}`
  - Response: Updated recommendation object.

---

## 🤖 AI Scoring Pipeline & Architecture

Zuga Mission Control scores recommendations dynamically rather than relying on static formulas. The priority score represents **ROI**:

$$\text{ROI} = \frac{\text{Traffic Opportunity} \times \text{Lead Intent}}{\text{Difficulty} \times \text{Implementation Effort}}$$

- **Traffic Opportunity:** Derived from crawler metrics (monthly search volume of keywords currently in rank #4–15).
- **Lead Intent:** High intent (e.g., "Corporate wellness yoga classes near me") ranks as a `1.0`, while low-intent/navigational queries rank lower.
- **Difficulty:** Extracted from keyword competitiveness indexes.
- **Implementation Effort:** Estimated based on code modification or article drafting requirements.
