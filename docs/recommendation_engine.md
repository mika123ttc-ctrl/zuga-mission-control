# Zuga Mission Control: Recommendation Engine MVP Architecture

The **Recommendation Engine** is the core intelligence of Zuga Mission Control. It processes normalized search visibility and website crawl inventory datasets to generate highly actionable, priority-ranked optimization recommendations focused strictly on organic growth, leads, and business revenue.

---

## 🌌 1. System Architecture (Version 1)

The system leverages a decoupled, independent rules pattern. Every recommendation rule is self-contained under `backend/recommendations/rules/`. Adding or removing a rule requires zero modifications to existing rules.

### Core Architecture Components

```text
       Manual CSV Uploads (GSC / Crawler SF or Sitebulb)
                              │
                              ▼
                     [ Ingestion Layer ] (backend/services/parsers.py)
                              │
                              ▼
               [ Normalized Database Schema ]
              (Page, GSCData, SERPRanking, etc.)
                              │
                              ▼
          [ Recommendation Engine Orchestrator ] (backend/recommendations/engine.py)
              ├── KeywordOpportunitiesRule
              ├── LowCTRRule
              ├── ThinContentRule
              ├── MissingMetadataRule
              ├── DuplicateMetadataRule
              ├── InternalLinksRule
              ├── OutdatedContentRule
              ├── CannibalizationRule
              └── TechnicalSEORule
                              │
                              ▼
                [ Weighted Scoring System ] (base.py)
                              │
                              ▼
                    [ Recommendation ] DB Models
                              │
                              ▼
               [ Live Dashboard Card Feed ]
```

---

## 🔄 2. Recommendation Rule Lifecycle

Each rule inherits from `BaseRule` (`backend/recommendations/rules/base.py`) and implements the `run` method:

1. **Trigger:** The orchestrator engine invokes `generate_recommendations(session, website_id, persist=True)`.
2. **Analysis:** The engine iterates through all registered rules, executing their `run()` methods.
3. **Database Queries:** The rule queries database-agnostic models (e.g., SQLite/PostgreSQL friendly queries) filtering on the given `website_id`.
4. **Scoring:** The rule computes a **Priority Score (0-100)** using mapped rating levels (`Very High`, `High`, `Medium`, etc.) and customizable weights:
   $$\text{Opportunity Score} = 0.35 \times \text{Impact} + 0.25 \times \text{Business Value} + 0.20 \times (100 - \text{Effort}) + 0.20 \times \text{Confidence}$$
5. **Aggregation:** The orchestrator aggregates all outputs, clears old pending (`Todo`) entries, and persists newly generated recommendations.

---

## ➕ 3. How to Add a New Rule

Adding a new rule to Zuga Mission Control is straightforward and requires only two steps:

### Step 1: Create the Rule File
Create a new file under `backend/recommendations/rules/your_rule_name.py` inheriting from `BaseRule`:

```python
from typing import List
from sqlalchemy.orm import Session
from backend.recommendations.rules.base import BaseRule
from backend.recommendations.schemas import RecommendationOutput

class YourNewRule(BaseRule):
    name = "Your New Rule Name"
    category = "Content" # or Technical SEO, Internal Linking, etc.

    def run(self, session: Session, website_id: int) -> List[RecommendationOutput]:
        recommendations = []

        # 1. Execute database query
        # 2. Map Rating Levels
        # 3. Calculate dynamic priority score using self.calculate_priority_score()
        # 4. Formulate business explanations
        # 5. Append RecommendationOutput

        return recommendations
```

### Step 2: Register in the Orchestrator
Open `backend/recommendations/engine.py`, import your rule, and register it inside `_register_default_rules()`:

```python
from backend.recommendations.rules.your_rule_name import YourNewRule

def _register_default_rules(self) -> None:
    # ...
    self.register_rule(YourNewRule(self.weights))
```

---

## 🛰️ 4. Data Ingestion Flow

To keep the rules engine decoupled from raw file imports, a generic ingestion layer in `backend/services/parsers.py` processes manual CSVs first, populating standardized database structures:

1. **Google Search Console Parser:** Normalizes standard GSC exports and updates `GSCData`, `Keyword`, and `WebsiteKeyword` tables.
2. **Website Crawl Parser:** Normalizes Screaming Frog/Sitebulb CSV outputs and updates `Page` details (URL, title, word count, indexability, canonical, internal links, load times).

This generic design protects the core code from breaking when transitioning from CSV uploads to direct API connectors in Version 2.

---

## 🤖 5. Future AI Readiness & Connector Integrations

### Future API Connectors
The database structures are built generic. Adding connectors like GA4, Ahrefs, Semrush, or GBP APIs simply requires writing a background cron service that invokes these APIs and writes directly into the normalized `pages`, `keywords`, `gsc_data`, etc. tables. No rule-engine modification is required!

### AI Recommendation Support
The database `Recommendation` model and schemas are **100% AI-ready**. They contain columns:
- `generator_type`: Configured to accept `rule`, `ai`, or `hybrid` values.
- `why_it_matters`: For generative reasoning blocks.
- `expected_seo_outcome` & `expected_business_outcome`: Translated direct business metrics.
- `supporting_data`: For structured JSON metadata context (ideal for feeding into LLM context prompts as source inputs).

In Version 2, an AI rule agent can run beside rule-based checks, querying the same normalized tables, sending contextual JSON arrays to an LLM, and saving hybrid recommendations with `generator_type='ai'` to display seamlessly in the same dashboard interface.
