# Zuga Mission Control

An intelligent, AI-first SEO Operating System designed for **Zuga Fitness**. Zuga Mission Control answers one critical question every morning: **"What are today's highest-ROI organic growth actions?"**

Instead of overwhelming charts, complex dashboards, and vanity graphs, it prioritizes actionable queues, keyword interception insights, and direct competitor tracking, acting as a personal SEO pilot for content editors and marketing teams.

---

## 🚀 Quick Start (Local Launch)

Ensure you have **Docker** and **Docker Compose** installed.

```bash
# Clone the repository
git clone https://github.com/zuga-fitness/zuga-mission-control.git
cd zuga-mission-control

# Spin up PostgreSQL, FastAPI Backend, and Next.js 15 Frontend
docker compose up --build
```

- **Frontend Interface:** [http://localhost:3000](http://localhost:3000)
- **FastAPI API Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Health Check:** [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

---

## 🌌 Core Features

1. **AI-First Priority Feed:** A dynamic, high-ROI recommended queue prioritising content updates, keyword gap targeting, and technical repairs.
2. **Interactive AI Copilot:** A conversation-based SEO engineer trained on corporate yoga, NRI fitness, and technical search authority.
3. **Keyword & Crawler Pipeline:** Automated crawlers to track online fitness trends and discover low-difficulty keyword clusters.
4. **Competitor Drift Engine:** Tracks competitor keyword rankings and automatically recommends counter-moves.

---

## 📁 Repository Directory Structure

```text
zuga-mission-control/
├── .github/workflows/       # GitHub Actions CI/CD workflows
├── backend/                  # FastAPI Application
│   ├── api/                 # Endpoints (v1, health, etc.)
│   ├── app/                 # Application Entrypoint & Main Initializers
│   ├── core/                # System Configuration, Logging, Settings
│   ├── database/            # Metadata and SQLAlchemy session providers
│   ├── models/              # Declarative SQLAlchemy models
│   ├── migrations/          # Alembic DB Migration Scripts & History
│   ├── services/            # Core business logic / decoupled services
│   ├── ai/                  # AI recommendation processors & LLM interfaces
│   ├── crawlers/            # Scrapers, site crawlers, search metrics parsers
│   ├── recommendations/     # Scoring, ROI evaluation models
│   ├── competitors/         # Competitor keyword drift models
│   ├── keywords/            # Search intent clusters & metrics
│   ├── backlinks/           # Backlink acquisition, broken links
│   ├── reports/             # Automatic status/SEO health reports
│   └── tests/               # Pytest suite
├── frontend/                 # Next.js 15 Web Application
│   ├── app/                 # App Router Pages, layouts, state
│   ├── components/          # Reusable Tailwind CSS + Radix UI primitives
│   ├── lib/                 # Shared utilities, API client helpers
│   ├── hooks/               # Custom React state hooks
│   ├── styles/              # Global variables and tailwind configs
│   └── public/              # Static icons, logos, metadata
├── docs/                     # Comprehensive Architecture & Project Docs
├── scripts/                  # Automated helper/seeding scripts
├── data/                     # Local data/crawler caches and SQLite (if dev)
├── docker/                   # Dockerfiles (Frontend / Backend)
├── docker-compose.yml        # Orchestration suite
├── pyproject.toml            # Python linters, formatters, pytest rules
├── LICENSE                   # Private proprietary license
└── README.md                 # Project entry point and quick start
```

---

## 📖 In-Depth System Documentation

Detailed files are located in the `docs/` folder:

- **[Product Vision](./docs/vision.md):** Detailed product philosophy, Zuga Fitness domain context, and daily editor workflows.
- **[Architectural Blueprint](./docs/architecture.md):** Clean Architecture, module decoupling boundaries, database schema concepts, and API contract layouts.
- **[Implementation Roadmap](./docs/roadmap.md):** Step-by-step phased building sequence, technical trade-offs, and risk mitigations.
- **[Engineering Principles](./docs/engineering-principles.md):** Design choices, SOLID code organization, and why Next.js 15 / FastAPI were selected.
- **[Contributing Guide](./docs/contributing.md):** Code guidelines, Ruff linting setups, formatting, and standard branch flows.
