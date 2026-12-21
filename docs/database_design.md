# Nexora Brain — Database Design (PostgreSQL + pgvector)

## 1. Core Principles
- **UUID primary keys** (`gen_random_uuid()`).
- **Multi-tenant by default:** Every business resource carries `organization_id` with `NOT NULL` and foreign key constraints.
- **Transactional consistency:** Deleting a document cascades to its `document_chunks` and `embeddings`.
- **Timestamps:** `created_at` and `updated_at` (`TIMESTAMPTZ`) on mutable tables.
- **Migrations:** Managed via Alembic (`database/migrations/`).

## 2. Normalized Entities

| Table | Key Columns | Purpose |
| --- | --- | --- |
| `users` | `id`, `auth_uid` (unique), `email` (unique), `full_name`, `created_at` | Authenticated user accounts |
| `organizations` | `id`, `name`, `slug` (unique), `plan_tier`, `created_at` | Tenant boundary |
| `organization_members` | `id`, `organization_id`, `user_id`, `role` (`owner`/`admin`/`member`/`viewer`) | RBAC membership (`UNIQUE(organization_id, user_id)`) |
| `documents` | `id`, `organization_id`, `uploaded_by`, `title`, `filename`, `storage_key`, `mime_type`, `file_size_bytes`, `page_count`, `status`, `error_message`, `deleted_at` | Uploaded PDF metadata & lifecycle |
| `document_chunks` | `id`, `organization_id`, `document_id`, `chunk_index`, `page_number`, `content`, `token_count` | Extracted text chunks with page citations |
| `embeddings` | `id`, `organization_id`, `document_id`, `chunk_id` (unique), `model_name`, `vector(384)` | pgvector embeddings (HNSW/IVFFlat index) |
| `conversations` | `id`, `organization_id`, `user_id`, `title`, `created_at`, `updated_at` | Chat threads |
| `messages` | `id`, `organization_id`, `conversation_id`, `role` (`user`/`assistant`), `content`, `citations_json`, `tokens_used`, `created_at` | Messages & source citations |
| `subscriptions` | `id`, `organization_id`, `plan_code`, `status`, `provider_sub_id`, `current_period_end` | SaaS subscription state (P2) |
| `payments` | `id`, `organization_id`, `subscription_id`, `amount_paise`, `currency`, `provider_payment_id` (unique), `status` | Razorpay payment ledger (P2) |
| `usage_records` | `id`, `organization_id`, `user_id`, `metric_type`, `quantity`, `period_month`, `created_at` | Quota enforcement & analytics |
| `audit_logs` | `id`, `organization_id`, `actor_user_id`, `action`, `resource_type`, `resource_id`, `metadata_json`, `created_at` | Security & compliance trail |
| `api_keys` | `id`, `organization_id`, `name`, `key_prefix`, `key_hash`, `revoked_at`, `created_at` | Hashed API keys (P2) |
| `feedback` | `id`, `organization_id`, `message_id`, `user_id`, `rating` (`-1`/`1`), `comment`, `created_at` | Answer quality feedback (P1) |

## 3. Indexes & Tenant Isolation
- Composite indexes starting with `organization_id`:
  - `idx_documents_org_status (organization_id, status)`
  - `idx_chunks_org_doc (organization_id, document_id, chunk_index)`
  - `idx_conversations_org_user (organization_id, user_id, updated_at DESC)`
  - `idx_usage_org_period (organization_id, period_month, metric_type)`
- Vector index on `embeddings.embedding` (HNSW cosine ops).
- **Row-Level Security (RLS):** Enable PostgreSQL RLS on tenant tables using `current_setting('app.current_org_id', true)::uuid` as defense-in-depth alongside FastAPI query scoping.

## 4. Data Retention
- Soft-deleted documents are purged (DB rows + storage object) within 7 days (or immediately on explicit delete request).
- Audit logs retained for 12 months.
- Zero plaintext secrets or payment card details stored anywhere in PostgreSQL.
