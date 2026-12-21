from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _register(email: str, password: str = "StrongPass123!", name: str = "Founder Test"):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": password,
            "organization_name": f"{name} Org",
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_auth_and_tenant_isolation():
    org_a = _register("orga@example.com", name="Org A")
    org_b = _register("orgb@example.com", name="Org B")
    headers_a = {"Authorization": f"Bearer {org_a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {org_b['access_token']}"}

    # Upload a minimal PDF with extractable text
    pdf_bytes = (
        b"%PDF-1.4\n"
        b"1 0 obj << /Type /Catalog >> endobj\n"
        b"(Nexora Brain provides grounded answers with exact source citations for enterprise teams.)\n"
        b"%%EOF\n"
    )
    up = client.post(
        "/api/v1/documents/upload",
        headers=headers_a,
        files={"file": ("policy.pdf", pdf_bytes, "application/pdf")},
    )
    assert up.status_code == 201, up.text
    doc_id = up.json()["id"]

    # Org A can list its document
    docs_a = client.get("/api/v1/documents", headers=headers_a).json()
    assert any(d["id"] == doc_id for d in docs_a)

    # Org B MUST NOT see or delete Org A's document
    docs_b = client.get("/api/v1/documents", headers=headers_b).json()
    assert not any(d["id"] == doc_id for d in docs_b)
    del_b = client.delete(f"/api/v1/documents/{doc_id}", headers=headers_b)
    assert del_b.status_code == 404

    # Reject non-PDF upload
    bad = client.post(
        "/api/v1/documents/upload",
        headers=headers_a,
        files={"file": ("notes.txt", b"hello world", "text/plain")},
    )
    assert bad.status_code == 400

    # Ask AI from Org A
    ask = client.post(
        "/api/v1/ai/ask",
        headers=headers_a,
        json={"question": "What does Nexora Brain provide?"},
    )
    assert ask.status_code == 200, ask.text
    body = ask.json()
    assert "answer" in body
    assert isinstance(body["citations"], list)

    # Org A can delete its own document
    del_a = client.delete(f"/api/v1/documents/{doc_id}", headers=headers_a)
    assert del_a.status_code == 200


def test_usage_and_org_isolation():
    org_a = _register("usage_a@example.com", name="Usage A")
    org_b = _register("usage_b@example.com", name="Usage B")
    headers_a = {"Authorization": f"Bearer {org_a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {org_b['access_token']}"}

    usage = client.get("/api/v1/usage/summary", headers=headers_a)
    assert usage.status_code == 200, usage.text
    assert "queries_used" in usage.json()

    orgs = client.get("/api/v1/organizations", headers=headers_a)
    assert orgs.status_code == 200, orgs.text
    assert len(orgs.json()) >= 1

    members_own = client.get(f"/api/v1/organizations/{org_a['organization_id']}/members", headers=headers_a)
    assert members_own.status_code == 200, members_own.text

    # Org B MUST NOT read Org A members
    members_cross = client.get(f"/api/v1/organizations/{org_a['organization_id']}/members", headers=headers_b)
    assert members_cross.status_code == 403
