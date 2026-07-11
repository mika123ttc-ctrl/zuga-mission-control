# Zuga Mission Control: Contributing Guidelines

Welcome to the **Zuga Mission Control** team! As an engineer on this project, you are expected to maintain the highest standards of code quality, structural clean architecture, and modularity. This document outlines how to configure your local setup and submit clean code.

---

## 🛠️ Local Environment Setup

### 1. Python Backend Development
We use **Python 3.12** for the API and background workers.
```bash
# Recommended: Create a virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install all development and testing dependencies
pip install -r requirements.txt
pip install -e .[dev,test]
```

### 2. Next.js Frontend Development
We use **Next.js 15** and **Node 22** for the web application.
```bash
cd frontend
npm install
npm run dev
```

---

## 🧼 Code Quality & Quality Gates

Before submitting any code, ensure all local checks pass.

### 1. Python Code Styling & Linting
We enforce formatting and linting via **Ruff**, **Black**, and **isort**. The configurations are pre-defined in `pyproject.toml`.
```bash
# Run Ruff linting
ruff check backend/

# Automatically fix simple warnings
ruff check backend/ --fix

# Format code with Black
black backend/

# Format imports with isort
isort backend/
```

### 2. Frontend Formatting & Linting
We enforce standard formatting via **Prettier** and **ESLint**.
```bash
cd frontend
# Run linter
npm run lint

# Run code formatter
npm run format
```

### 3. Pre-Commit Hooks
We use `pre-commit` to guarantee that code quality checks run automatically before every git commit.
```bash
# Install pre-commit (if not installed)
pip install pre-commit

# Install hooks into git
pre-commit install
```

---

## 🧪 Testing Guidelines

No code should go to production without automated test coverage.

### 1. Backend Testing with Pytest
Write unit and integration tests inside `backend/tests/`. Keep them fast and isolated. Use mocks for databases and external APIs.
```bash
# Run pytest suite
python3 -m pytest
```

### 2. Frontend Unit Testing with Vitest
For utility functions, React hooks, or individual components, write Vitest tests inside `frontend/__tests__/`.
```bash
cd frontend
npm run test
```

### 3. End-to-End Testing with Playwright
To verify whole-page workflows, user flow state, and layouts, use Playwright.
```bash
cd frontend
npx playwright test
```

---

## 📌 Git Commit & Branching Flow

To keep the git history clean and understandable:

- **Branch Naming Scheme:**
  - Features: `feat/short-description`
  - Bug fixes: `fix/short-description`
  - Docs or DevOps: `chore/short-description`

- **Commit Message Convention:**
  - Follow the **Conventional Commits** standard:
    - `feat(api): add health check service endpoint`
    - `fix(frontend): adjust priority list filter alignment`
    - `docs(vision): clarify NRI target fitness audience details`
  - Keep the subject line under 50 characters, capitalize it, and do not end it with a period.
