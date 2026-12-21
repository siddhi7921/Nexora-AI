# NEXORA AI — Nexora Brain MVP (Phase 2)

**"Intelligence That Works for You."**

> **Status:** Phase 2 MVP implemented (temporary internal project name pending IP India / MCA clearance).  
> **Important:** No domain purchased, no company registered, no production deployment, no git push performed.

## Quick Local Setup

### 1. Environment Variables
```bash
cp .env.example .env
```

### 2. Backend (FastAPI + SQLAlchemy + RAG)
Requires Python 3.11+:
```bash
cd apps/api
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API health check: `http://localhost:8000/health`  
Interactive docs: `http://localhost:8000/docs`

For PostgreSQL + `pgvector` production/staging setup, run:
```bash
psql "$DATABASE_URL" -f database/migrations/001_initial_schema.sql
```

### 3. Run Backend Automated Tests
```bash
cd apps/api
set PYTHONPATH=.
pytest ..\..\tests\test_api_and_security.py -v
```

### 4. Frontend (React + TypeScript + Vite)
Requires Node.js 18+:
```bash
cd apps/web
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api` and `/health` to `http://localhost:8000`.

## Documentation
- [`docs/implementation_notes.md`](docs/implementation_notes.md) — Phase 1 audit & Phase 2 decisions
- [`docs/business_plan.md`](docs/business_plan.md)
- [`docs/brand_identity.md`](docs/brand_identity.md)
- [`docs/product_requirements.md`](docs/product_requirements.md)
- [`docs/architecture.md`](docs/architecture.md)
- [`docs/database_design.md`](docs/database_design.md)
- [`docs/api_documentation.md`](docs/api_documentation.md)
- [`docs/ui_ux_plan.md`](docs/ui_ux_plan.md)
- [`docs/security_policy.md`](docs/security_policy.md)
- [`docs/financial_plan.md`](docs/financial_plan.md)
- [`docs/roadmap.md`](docs/roadmap.md)
