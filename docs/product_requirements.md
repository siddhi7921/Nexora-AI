# Nexora Brain — Product Requirements Document (PRD)

## 1. Product Overview
- **Product:** Nexora Brain
- **Category:** AI-powered Enterprise Knowledge & Document Intelligence Platform
- **Goal:** Enable businesses to upload PDFs and ask natural-language questions, receiving accurate, grounded answers with verifiable source citations.

## 2. Phased Feature Scope

### P0 — Essential MVP (Build & Validate First)
| # | Feature | Acceptance Criteria |
| --- | --- | --- |
| 1 | User registration & authentication | Secure signup, login, logout via Firebase Auth or JWT; hashed credentials if local |
| 2 | PDF upload & validation | Accept `.pdf` only, enforce max size (e.g., 20 MB), verify MIME/magic bytes |
| 3 | Text extraction & OCR | PyMuPDF for digital PDFs; fallback to Tesseract/EasyOCR for scanned pages |
| 4 | Preprocessing & chunking | Normalize whitespace, split with overlap (e.g., 500–800 tokens, 100 overlap), preserve page numbers |
| 5 | Embeddings & vector search | Generate embeddings (Sentence Transformers `all-MiniLM-L6-v2` or Gemini embeddings); store in PostgreSQL `pgvector` |
| 6 | RAG Q&A with source citations | Retrieve top-K tenant-scoped chunks; LLM answers strictly from context with `[doc_name, page]` citations |
| 7 | Document management dashboard | List documents, status (`queued`, `processing`, `ready`, `failed`), page count, upload date |
| 8 | Conversation history | Persist conversations and messages per user/org; reload past threads |
| 9 | Error handling & responsive UI | Clear loading/empty/error states; usable on desktop and mobile |

### P1 — Product Expansion (Post-P0 Validation)
1. Organization workspaces & multi-user invites.
2. Role-based access control (`owner`, `admin`, `member`, `viewer`).
3. Usage tracking (queries, documents, OCR pages, tokens) & quota limits.
4. Admin dashboard & basic document analytics.
5. Soft/hard document deletion (removing chunks, embeddings, and stored file).
6. Thumbs up/down answer feedback collection.

### P2 — Commercial Features (Post-Pilot Revenue)
1. Subscription plans (Starter ₹499, Business ₹1,999, Enterprise custom).
2. Razorpay checkout & verified webhook billing.
3. Billing dashboard & invoices.
4. Organization-level permissions & API keys.
5. External integrations (WhatsApp Business, Google Drive, Slack).
6. Advanced reporting & private/enterprise deployment options.

## 3. Non-Functional Requirements
- **Accuracy:** If retrieved context does not support an answer, the assistant must say so rather than hallucinate.
- **Isolation:** Zero cross-tenant leakage across documents, chunks, embeddings, and conversations.
- **Latency:** Target `< 5s` typical Q&A response (excluding first cold start on free-tier hosting).
- **Cost Discipline:** Use free/low-cost tiers and open-source parsing/OCR first.
