-- Migration 002: Safe, idempotent RLS + FORCE ROW LEVEL SECURITY on all 11 tenant-scoped tables.
-- Safe to apply to existing databases and safe to re-run without dropping data.

DO $$
DECLARE
    tbl TEXT;
    tenant_tables TEXT[] := ARRAY[
        'documents',
        'document_chunks',
        'embeddings',
        'conversations',
        'messages',
        'usage_records',
        'audit_logs',
        'feedback',
        'subscriptions',
        'payments',
        'api_keys'
    ];
BEGIN
    FOREACH tbl IN ARRAY tenant_tables LOOP
        IF to_regclass('public.' || tbl) IS NULL THEN
            RAISE EXCEPTION 'Required tenant table "%" is missing. Run 001_initial_schema.sql first.', tbl;
        END IF;

        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', tbl);
        EXECUTE format('ALTER TABLE public.%I FORCE ROW LEVEL SECURITY', tbl);
    END LOOP;
END
$$;
