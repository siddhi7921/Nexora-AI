# NEXORA AI — System Architecture

## 1. High-Level Data Flow

```mermaid
flowchart LR
    U[Customer Browser] --> W["React + TS Web App (Vercel)"]
    W --> A["Auth Layer (Firebase Auth / JWT)"]
    W --> API["FastAPI Backend (Render)"]
    API --> DP["Document Processor (PyMuPDF + OCR)"]
    DP --> CH[Chunker & Metadata Extractor]
    CH --> EM["Embedding Adapter (Sentence Transformers / Gemini)"]
    EM --> DB[("PostgreSQL + pgvector")]
    API --> RET["Tenant-Scoped Vector Retrieval"]
    DB --> RET
    RET --> RAG["RAG Orchestrator & Prompt Guardrails"]
    RAG --> LLM["LLM Provider (Gemini / OpenAI)"]
    LLM --> RAG
    RAG --> API
    API --> W
```

## 2. Component Responsibilities

| Component | Tech | Responsibility |
| --- | --- | --- |
| **Web Frontend** (`apps/web`) | React, TypeScript, Tailwind CSS | Landing page, auth UI, dashboard, document uploads, cited chat UI |
| **Backend API** (`apps/api`) | Python, FastAPI, Pydantic | Auth verification, RBAC, validation, rate limiting, orchestration, logging |
| **Document Processing** (`ai/document_processing`) | PyMuPDF, Tesseract/EasyOCR | Validate PDF, extract text, OCR scanned pages, clean & chunk with page metadata |
| **Embeddings** (`ai/embeddings`) | Sentence Transformers / Gemini | Generate fixed-dimension vectors for chunks and queries |
| **Retrieval** (`ai/retrieval`) | PostgreSQL + `pgvector` | Cosine similarity search strictly filtered by `organization_id` |
| **RAG Engine** (`ai/rag`) | Prompt templates + LLM API | Inject retrieved chunks, enforce grounding & prompt-injection defense, return citations |
| **Database** (`database/`) | PostgreSQL + pgvector | Relational metadata, tenant boundaries, vector storage, usage & audit logs |

## 3. Authentication & Tenant Flow
1. User authenticates via Firebase Auth (or JWT session in dev).
2. Frontend attaches `Authorization: Bearer <token>` on every API request.
3. FastAPI middleware verifies token signature, resolves `user_id` and active `organization_id` + role from PostgreSQL.
4. Every DB query is scoped by `organization_id` (enforced in repository layer and reinforced via PostgreSQL Row-Level Security where supported).

## 4. Deployment Architecture (Bootstrapped Free/Low-Cost)
- **Frontend:** Vercel (free tier, HTTPS, preview deploys).
- **Backend:** Render Web Service (free/starter tier; Docker-ready).
- **Database:** Managed PostgreSQL with `pgvector` (e.g., Supabase or Neon free tier).
- **File Storage:** Local disk in dev; private object storage bucket (e.g., Supabase Storage / S3-compatible) in production — never public URLs.
- **Version Control:** GitHub (manual push only after founder approval).

## 5. Architectural Decision Notes
- **Why FastAPI + pgvector over a separate vector DB?** Cuts infra complexity and cost to ₹0 initially while guaranteeing transactional consistency between document deletion and embedding deletion.
- **Why Sentence Transformers option?** Local/CPU `all-MiniLM-L6-v2` (384 dims) keeps embedding API cost near zero during testing, with an adapter interface to swap to Gemini/OpenAI embeddings later.
- **Why no microservices yet?** A clean modular monolith is faster, cheaper, and easier for a solo founder to secure and maintain.
