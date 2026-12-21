"""Phase 2D — Real PostgreSQL + pgvector + Non-Superuser RLS Verification Suite.

Run locally against a dedicated PostgreSQL + pgvector test database (NOT production):
    set TEST_POSTGRES_URL=postgresql+psycopg://nexora_app:pass@localhost:5432/nexora_test
    set PYTHONPATH=apps/api
    pytest tests/test_postgres_rls_and_vector.py -v
"""
import os
import uuid

import pytest
from sqlalchemy import create_engine, inspect, text

EXPECTED_TABLES = {
    "users",
    "organizations",
    "organization_members",
    "documents",
    "document_chunks",
    "embeddings",
    "conversations",
    "messages",
    "usage_records",
    "audit_logs",
    "feedback",
    "subscriptions",
    "payments",
    "api_keys",
}


@pytest.fixture(scope="module")
def pg_engine():
    url = os.getenv("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("TEST_POSTGRES_URL not set; skipping live PostgreSQL/pgvector/RLS tests.")
    engine = create_engine(url, future=True)
    yield engine
    engine.dispose()


def test_all_14_tables_exist(pg_engine):
    tables = set(inspect(pg_engine).get_table_names())
    missing = EXPECTED_TABLES - tables
    assert not missing, f"Missing PostgreSQL tables: {sorted(missing)}"


def test_embeddings_vector_384_column(pg_engine):
    with pg_engine.connect() as conn:
        row = conn.execute(
            text(
                """
                SELECT format_type(a.atttypid, a.atttypmod)
                FROM pg_attribute a
                JOIN pg_class c ON a.attrelid = c.oid
                WHERE c.relname = 'embeddings' AND a.attname = 'vector'
                """
            )
        ).fetchone()
    assert row is not None and row[0] == "vector(384)", f"Unexpected vector type: {row}"


def test_rls_blocks_missing_context_and_cross_tenant_reads(pg_engine):
    org_a = str(uuid.uuid4())
    org_b = str(uuid.uuid4())
    with pg_engine.connect() as conn:
        trans = conn.begin()
        # No org context set -> must return 0 rows on tenant-scoped table
        rows_none = conn.execute(text("SELECT id FROM documents")).fetchall()
        assert rows_none == []

        # Set context for Org A, rollback must not retain it
        conn.execute(text("SELECT set_config('app.current_org_id', :org_id, true)"), {"org_id": org_a})
        current_a = conn.execute(text("SELECT current_setting('app.current_org_id', true)")).scalar()
        assert current_a == org_a
        trans.rollback()

    with pg_engine.connect() as conn:
        after_rollback = conn.execute(text("SELECT current_setting('app.current_org_id', true)")).scalar()
        assert after_rollback in (None, ""), f"Tenant context leaked across transaction: {after_rollback}"
        conn.execute(text("SELECT set_config('app.current_org_id', :org_id, true)"), {"org_id": org_b})
        current_b = conn.execute(text("SELECT current_setting('app.current_org_id', true)")).scalar()
        assert current_b == org_b


def test_role_is_not_superuser_or_bypassrls(pg_engine):
    with pg_engine.connect() as conn:
        row = conn.execute(
            text(
                """
                SELECT rolsuper, rolbypassrls
                FROM pg_roles
                WHERE rolname = current_user
                """
            )
        ).fetchone()
    assert row is not None
    assert row[0] is False, "Database test role must NOT be a superuser"
    assert row[1] is False, "Database test role must NOT have BYPASSRLS"


def test_cross_organization_rls_isolation(pg_engine):
    """Verify Org A cannot read, update, or delete Org B documents under RLS."""
    org_a = str(uuid.uuid4())
    org_b = str(uuid.uuid4())
    doc_a = str(uuid.uuid4())
    doc_b = str(uuid.uuid4())

    with pg_engine.connect() as conn:
        trans = conn.begin()
        # Insert parent organizations
        conn.execute(
            text("INSERT INTO organizations (id, name, slug) VALUES (:id, :name, :slug)"),
            [{"id": org_a, "name": "Org A", "slug": f"org-a-{org_a[:8]}"},
             {"id": org_b, "name": "Org B", "slug": f"org-b-{org_b[:8]}"}],
        )

        # Insert Doc A under Org A context
        conn.execute(text("SELECT set_config('app.current_org_id', :org_id, true)"), {"org_id": org_a})
        conn.execute(
            text(
                """
                INSERT INTO documents (id, organization_id, title, filename, storage_key, mime_type, file_size_bytes)
                VALUES (:id, :org_id, 'Doc A', 'a.pdf', 'a.pdf', 'application/pdf', 100)
                """
            ),
            {"id": doc_a, "org_id": org_a},
        )

        # Switch to Org B context and insert Doc B
        conn.execute(text("SELECT set_config('app.current_org_id', :org_id, true)"), {"org_id": org_b})
        conn.execute(
            text(
                """
                INSERT INTO documents (id, organization_id, title, filename, storage_key, mime_type, file_size_bytes)
                VALUES (:id, :org_id, 'Doc B', 'b.pdf', 'b.pdf', 'application/pdf', 100)
                """
            ),
            {"id": doc_b, "org_id": org_b},
        )

        # Switch back to Org A: must see Doc A, must NOT read/update/delete Doc B
        conn.execute(text("SELECT set_config('app.current_org_id', :org_id, true)"), {"org_id": org_a})
        own_ids = {str(r[0]) for r in conn.execute(text("SELECT id FROM documents")).fetchall()}
        assert doc_a in own_ids
        assert doc_b not in own_ids

        updated = conn.execute(
            text("UPDATE documents SET title = 'Hacked' WHERE id = :id"),
            {"id": doc_b},
        ).rowcount
        assert updated == 0

        deleted = conn.execute(
            text("DELETE FROM documents WHERE id = :id"),
            {"id": doc_b},
        ).rowcount
        assert deleted == 0

        # Invalid/empty context must return 0 rows
        conn.execute(text("SELECT set_config('app.current_org_id', '', true)"))
        assert conn.execute(text("SELECT id FROM documents")).fetchall() == []

        trans.rollback()


TENANT_TABLES = (
    "documents",
    "document_chunks",
    "embeddings",
    "conversations",
    "messages",
    "usage_records",
    "audit_logs",
    "feedback",
    "subscriptions",
    "payments",
    "api_keys",
)


def test_all_11_tenant_tables_have_rls_and_force(pg_engine):
    with pg_engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT relname, relrowsecurity, relforcerowsecurity
                FROM pg_class
                WHERE relname = ANY(:tables)
                """
            ),
            {"tables": list(TENANT_TABLES)},
        ).fetchall()
    by_name = {r[0]: (r[1], r[2]) for r in rows}
    for tbl in TENANT_TABLES:
        assert tbl in by_name, f"Missing table: {tbl}"
        assert by_name[tbl][0] is True, f"RLS not enabled on {tbl}"
        assert by_name[tbl][1] is True, f"FORCE RLS not enabled on {tbl}"
