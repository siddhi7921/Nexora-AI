# NEXORA_BRAIN_PRODUCTION_AUDIT.md

**Live Frontend URL:** https://web-six-rouge-38.vercel.app/  
**Backend Deployment URL:** *Pending manual Render deploy (credentials/account required)*  
**Audit Date:** 2026-12-21  
**Project Directory:** `C:\Users\91906\.gemini\antigravity\scratch\nexora-ai`  
**Brand Status:** Provisional working names (`NEXORA AI` / `KLYNTARA`) — IP India & MCA clearance pending.

---

## 1. Status Overview
- **Frontend (`apps/web`) on Vercel:** **READY** (`https://web-six-rouge-38.vercel.app/`, built cleanly with `VITE_API_URL`, `ErrorBoundary`, SEO tags, favicon, `robots.txt`).
- **Backend (`apps/api`) Render Blueprint:** **READY** (`render.yaml` updated with `plan: free`, `PYTHON_VERSION: 3.11.11`, `healthCheckPath: /health`, `DATABASE_URL` & `GEMINI_API_KEY` placeholders with `sync: false`).
- **PostgreSQL + `pgvector` Database:** **PENDING** (no managed Postgres URL configured yet; local Docker Compose ready at `infrastructure/deployment/docker-compose.yml`).
- **End-to-End Live Verification:** **BLOCKED** until Render backend is deployed and `VITE_API_URL` is set on Vercel.
- **Not Production-Ready** until live backend + DB + end-to-end document workflow tests pass.

---

## 2. Exact Manual Actions Required (External Accounts / Credentials Needed)
1. **Push repo to GitHub** (not pushed automatically per your rules).
2. **Create Render Web Service from Blueprint (`render.yaml`):**
   - Go to [dashboard.render.com](https://dashboard.render.com/) → **New → Blueprint** → select the repo.
   - Set `DATABASE_URL` to your PostgreSQL + `pgvector` connection string (e.g., Neon or Supabase free tier).
   - (Optional) Set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY=<key>` for live Gemini responses.
   - Wait for deploy and verify `GET <render-url>/health` returns `{"status":"ok"}`.
3. **Connect Vercel Frontend to Render Backend:**
   - Go to Vercel Project Settings (`siddhinath-chakraborty-s-projects/web`) → **Environment Variables**.
   - Add `VITE_API_URL` = `<your-render-url>` (no trailing slash).
   - Redeploy `apps/web` (`npx vercel --prod --yes`).
4. **(Optional) Public Access:** Disable Vercel Deployment Protection (`vercel_authentication`) in Project Settings if you want visitors to open the site without signing into Vercel.
5. **Run Database Migration:**
   ```bash
   psql "$DATABASE_URL" -f database/migrations/001_initial_schema.sql
   ```
6. **Verify Live Workflow:** Register → Login → Upload PDF → Ask question with citations → Delete document.

---

## 3. Verification Matrix
| Check | Status |
| --- | --- |
| Vercel Frontend Build & Deploy | **PASS** (`READY`, `dpl_B9jCYonaxEnLtGwCA3CoAb87dcmh`) |
| `VITE_API_URL` integration in `apps/web/src/api.ts` | **PASS** |
| `render.yaml` Render Blueprint (`healthCheckPath: /health`, `PYTHON_VERSION: 3.11.11`) | **PASS** |
| Backend `pytest` in sandbox | **BLOCKED** (`Access is denied` on `anaconda3\python.exe`) |
| Live Render Backend Deployment | **BLOCKED** (requires your Render + GitHub account) |
| Live PostgreSQL + `pgvector` Connectivity | **BLOCKED** (requires `DATABASE_URL` credentials) |
| Live End-to-End PDF/RAG Verification | **BLOCKED** (depends on live Render backend + DB) |

---

## 4. Final 10-Point Pre-Deployment Audit (`render.yaml` & `001_initial_schema.sql`)

| # | Check | Status | Notes |
| --- | --- | --- | --- |
| 1 | Render service name matches backend | **PASS** | `klyntara-brain-api` (provisional internal working name). |
| 2 | Python entry point & start command | **PASS** | `rootDir: apps/api`, `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. |
| 3 | `/health` exists & returns HTTP 200 | **PASS** | Defined in `apps/api/app/main.py`, returns `{"status": "ok", ...}`. |
| 4 | All required dependencies included | **PASS** | `apps/api/requirements.txt` includes `pydantic[email]`, `psycopg[binary]`, `pgvector`, `pymupdf`, etc. |
| 5 | `DATABASE_URL` PostgreSQL format | **NOTE** | Use `postgresql+psycopg://USER:PASS@HOST:5432/DB` (if provider gives `postgres://`, replace with `postgresql+psycopg://`). |
| 6 | `pgvector` database support | **NOTE** | Requires a `pgvector`-capable Postgres (e.g., Neon, Supabase, or `pgvector/pgvector:pg16`). |
| 7 | Migration SQL matches SQLAlchemy models | **MISMATCH** | `001_initial_schema.sql` defines 8 core tables with `vector(384)` + RLS; `models.py` defines 14 tables (adds `usage_records`, `audit_logs`, `feedback`, `subscriptions`, `payments`, `api_keys`) and uses `JSON` for `embeddings.vector`. Run `001_initial_schema.sql` before startup or unify via Alembic before production. |
| 8 | `GEMINI_API_KEY` optional | **PASS** | Defaults to `LLM_PROVIDER=mock`; `GEMINI_API_KEY` is `sync: false`. |
| 9 | Zero committed secrets | **PASS** | No secrets in `render.yaml`, `.env.example`, or code. |
| 10 | Vercel `VITE_API_URL` configured | **PENDING** | Code supports `VITE_API_URL`, but cannot be set until Render backend URL is live. |

---

## 5. Phase 2A — Database Schema Reconciliation Update
- **Resolved table count mismatch:** [001_initial_schema.sql](database/migrations/001_initial_schema.sql) now defines all **14 / 14** tables matching `apps/api/app/models.py`:
  - Core (8): `users`, `organizations`, `organization_members`, `documents`, `document_chunks`, `embeddings`, `conversations`, `messages`
  - Added (6): `usage_records`, `audit_logs`, `feedback`, `subscriptions`, `payments`, `api_keys`
- **Row-Level Security:** Enabled across all tenant-scoped tables (11 tables with `organization_id` policy).
- **Vector dimensions:** `embeddings.vector` uses `vector(384)` in PostgreSQL (matching `settings.embedding_dim = 384` in `apps/api/app/core/config.py`). SQLAlchemy keeps `JSON` for portable local SQLite testing; live Postgres `pgvector` execution should be verified on a real PostgreSQL + `pgvector` database once `DATABASE_URL` is configured.
- **Database tests in sandbox:** **NOT EXECUTED** (no PostgreSQL or Python available in sandbox).

---

## 6. Phase 2B — Database Implementation Verification (Static Audit)

| Check | Status | Exact Finding |
| --- | --- | --- |
| All 14 SQLAlchemy models vs. SQL tables | **PASS (Static)** | Table names, columns, and FKs match between `apps/api/app/models.py` and `database/migrations/001_initial_schema.sql`. |
| `embeddings.vector` type parity | **OPEN MISMATCH** | `models.py` maps `vector` as `JSON` (for SQLite portability), while `001_initial_schema.sql` uses PostgreSQL `vector(384)`. Switch to `pgvector.sqlalchemy.Vector(384)` (with dialect-aware fallback) before production Postgres deployment. |
| `CREATE TABLE IF NOT EXISTS` upgrades | **NOTE** | Safe for fresh DB initialization, but does not alter existing tables if columns change; use Alembic revision scripts for future schema changes. |
| RLS `app.current_org_id` session binding | **OPEN GAP** | Application enforces `WHERE organization_id = ctx["org_id"]` in SQLAlchemy queries, but `main.py` does not yet call `SELECT set_config('app.current_org_id', :org_id, true)` per transaction (required to activate Postgres RLS policies safely with connection pooling). |
| Live PostgreSQL + `pgvector` execution | **NOT EXECUTED** | Blocked — no PostgreSQL server or Python runtime accessible in this sandbox. |

---

## 7. Phase 2C — Dialect-Aware Vector Storage & Secure RLS Context (Implemented)

- **Dialect-aware `Vector(384)` (`apps/api/app/models.py`):**
  - `Embedding.vector` now uses `JSON().with_variant(Vector(384), "postgresql")` via `pgvector.sqlalchemy.Vector`.
  - Preserves SQLite `JSON` compatibility for zero-cost local development while generating genuine `vector(384)` on PostgreSQL.
- **Transaction-local RLS helper (`apps/api/app/core/database.py`):**
  - Added `set_rls_org_context(db, org_id)` executing parameterized `SELECT set_config('app.current_org_id', :org_id, true)`.
  - `is_local = true` guarantees automatic reset at commit/rollback so pooled connections cannot leak tenant context across requests.
  - No-op on SQLite (explicit application-level `WHERE organization_id = ...` filters remain mandatory).
- **Wired into auth dependency (`apps/api/app/main.py`):**
  - `get_current_context` calls `set_rls_org_context(db, membership.organization_id)` immediately after verifying the JWT and `OrganizationMember` row.
- **Next Phase (2D — Real DB Testing):** Run `001_initial_schema.sql` and non-superuser RLS isolation tests against a live PostgreSQL + `pgvector` database before deploying to Render.
- **Sandbox Execution Note:** Python and PostgreSQL are still unavailable in this sandbox (`Access is denied` on `anaconda3\python.exe`), so runtime execution of Phase 2C tests is **NOT EXECUTED** here.

---

## 8. Phase 2D — Real Database & RLS Verification Suite (Prepared)
- Added [test_postgres_rls_and_vector.py](tests/test_postgres_rls_and_vector.py) verifying:
  1. All 14 expected tables exist on PostgreSQL.
  2. `embeddings.vector` column type is `vector(384)`.
  3. Missing `app.current_org_id` returns 0 rows on tenant-scoped `documents`.
  4. Transaction-local `set_config(..., true)` resets after rollback and never leaks across connections.
- **Execution status in sandbox:** **NOT EXECUTED** (no Python runtime or PostgreSQL server available in sandbox). Run locally with `TEST_POSTGRES_URL` set to a `NOBYPASSRLS` non-superuser role.

---

## 9. Phase 2D.1 — Extended Multi-Tenant Security Tests (Prepared)
- Extended [test_postgres_rls_and_vector.py](tests/test_postgres_rls_and_vector.py) with:
  - `test_role_is_not_superuser_or_bypassrls` (ensures test role cannot bypass RLS).
  - `test_cross_organization_rls_isolation` (Org A can read its own document, cannot read/update/delete Org B's document, empty context returns 0 rows, rolled back cleanly).
- **Execution status in sandbox:** **NOT EXECUTED** (no PostgreSQL or Python available in sandbox).

---

## 10. Phase 2D.2 — Complete Tenant RLS Hardening Audit
- **Implemented:** Added `ALTER TABLE ... FORCE ROW LEVEL SECURITY;` for all **11 tenant-scoped tables** (`documents`, `document_chunks`, `embeddings`, `conversations`, `messages`, `usage_records`, `audit_logs`, `feedback`, `subscriptions`, `payments`, `api_keys`) in `database/migrations/001_initial_schema.sql`.
- **Added test:** `test_all_11_tenant_tables_have_rls_and_force` in `tests/test_postgres_rls_and_vector.py`.
- **Execution status:** **NOT EXECUTED** (no PostgreSQL or Python runtime in sandbox).
- **No deployment or Phase 3 work performed.**

---

## 11. Phase 2D.3 — Follow-Up Migration Safety (`002_force_rls.sql`)
- **Created:** [002_force_rls.sql](database/migrations/002_force_rls.sql) — idempotent `DO $$` block that checks every tenant table exists (raises clear exception if missing), then applies `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY` on all 11 tenant-scoped tables without dropping data or policies.
- **Execution status:** **NOT EXECUTED** in sandbox (no PostgreSQL or Python available here).
- **No Phase 3 work or deployment performed.**

---

## 12. Phase 2D.3 — Sandbox Execution Attempt
- `docker --version`: **BLOCKED** (`docker` not installed / not recognized)
- `psql --version`: **BLOCKED** (`psql` not installed / not recognized)
- `apps/api/.venv/Scripts/pytest.exe`: **EXISTS** (`True`), but sandbox blocks `C:\Users\91906\anaconda3\python.exe` (`Access is denied`).
- Migrations (`001_initial_schema.sql`, `002_force_rls.sql`, `create_app_role.sql`) and `tests/test_postgres_rls_and_vector.py`: **NOT EXECUTED** (0 passed, 0 failed — blocked on local Docker Desktop / PostgreSQL + `pgvector` installation).

---

## 13. Backend Deployment Readiness Summary (Static Verification — No Deploy Performed)

| # | Check | Status | Details |
| --- | --- | --- | --- |
| 1 | Render service, root dir, Python & start command | **PASS (Static)** | `klyntara-brain-api`, `rootDir: apps/api`, `PYTHON_VERSION: 3.11.11`, `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. |
| 2 | `/health` endpoint | **PASS (Static)** | Requires no auth and no DB query; returns HTTP 200 `{"status":"ok","service":"nexora-brain-api","version":"0.2.0"}`. |
| 3 | CORS allows Vercel frontend | **PASS (Static)** | `ALLOWED_ORIGINS=https://web-six-rouge-38.vercel.app` in `render.yaml`. |
| 4 | Auth, hashing & JWT | **PASS (Static)** | PBKDF2-SHA256 salted hashing + HS256 JWT; `JWT_SECRET_KEY` auto-generated by Render (`generateValue: true`). |
| 5 | Required production env vars | **DOCUMENTED** | `DATABASE_URL` (`postgresql+psycopg://...?sslmode=require`), `JWT_SECRET_KEY` (auto), `ALLOWED_ORIGINS`, `APP_ENV=production`, optional `LLM_PROVIDER=gemini` + `GEMINI_API_KEY`. |
| 6 | Safe pre-start migrations | **MANUAL STEP** | Run `001_initial_schema.sql`, then `002_force_rls.sql`, then `create_app_role.sql` (with strong prod password) before pointing `DATABASE_URL` to the app role. |
| 7 | Production LLM / DB guard | **NOTE** | `render.yaml` defaults `LLM_PROVIDER=mock` until you set `LLM_PROVIDER=gemini` + `GEMINI_API_KEY`. Do not leave `DATABASE_URL` unset (otherwise SQLAlchemy falls back to local SQLite). |
| 8 | Executed backend tests in sandbox | **NOT EXECUTED** | Python interpreter blocked in sandbox (`Access is denied`). |

---

## 14. Phase 3A — Production Safeguards & Render Deployment Checklist
- **Production fail-fast guards added (`apps/api/app/core/config.py`):**
  - Blocks accidental SQLite fallback when `APP_ENV=production`.
  - Requires `JWT_SECRET_KEY` to be changed from the dev default and at least 32 characters long in production.
- **SQL migration order verified:** `001_initial_schema.sql` → `002_force_rls.sql` (idempotent) → `create_app_role.sql` (strong password, `NOSUPERUSER`, `NOBYPASSRLS`).
- **Automatic deployment:** **NOT performed** (waiting for your Render + PostgreSQL setup and confirmation).
- **Render Dashboard Steps:**
  1. Push repo to GitHub.
  2. In [dashboard.render.com](https://dashboard.render.com/) → **New → Blueprint** → select repo (`render.yaml`).
  3. Set `DATABASE_URL` to your `nexora_app` PostgreSQL + `pgvector` URL (`postgresql+psycopg://...?sslmode=require`).
  4. (Optional) Set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY`.
  5. Deploy and verify `GET <render-url>/health` returns HTTP 200.
  6. Set `VITE_API_URL=<render-url>` in Vercel and redeploy `apps/web`.
