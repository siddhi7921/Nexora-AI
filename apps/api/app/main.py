from datetime import datetime, timezone
import hashlib
import logging
from pathlib import Path
import re
import uuid

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import Base, engine, get_db, set_rls_org_context
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.models import (
    AuditLog,
    Conversation,
    Document,
    DocumentChunk,
    Embedding,
    Message,
    Organization,
    OrganizationMember,
    UsageRecord,
    User,
)
from app.schemas import AskRequest, AuthResponse, LoginRequest, RegisterRequest
from app.services.rag import (
    chunk_pages,
    cosine_similarity,
    embed_text_local,
    extract_pdf_pages,
    generate_grounded_answer,
)

logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("nexora-api")

Base.metadata.create_all(bind=engine)

app = FastAPI(title=f"{settings.app_name} — Nexora Brain API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bearer_scheme = HTTPBearer(auto_error=False)


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "workspace"
    return f"{base}-{uuid.uuid4().hex[:6]}"


def get_current_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> dict:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    user = db.get(User, payload.get("sub"))
    org_id = payload.get("org_id")
    if not user or not org_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session.")

    membership = db.execute(
        select(OrganizationMember).where(
            OrganizationMember.user_id == user.id,
            OrganizationMember.organization_id == org_id,
        )
    ).scalar_one_or_none()
    if not membership:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Organization access denied.")

    set_rls_org_context(db, membership.organization_id)
    return {"user": user, "org_id": membership.organization_id, "role": membership.role}


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "nexora-brain-api", "version": "0.2.0"}


@app.post(f"{settings.api_prefix}/auth/register", response_model=AuthResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.execute(select(User).where(User.email == payload.email.lower())).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered.")

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
    )
    org_name = (payload.organization_name or f"{user.full_name}'s Workspace").strip()
    org = Organization(name=org_name, slug=_slugify(org_name))
    db.add_all([user, org])
    db.flush()

    member = OrganizationMember(organization_id=org.id, user_id=user.id, role="owner")
    db.add(member)
    db.commit()

    token = create_access_token(user.id, org.id, member.role)
    return AuthResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        organization_id=org.id,
        organization_name=org.name,
        role=member.role,
    )


@app.post(f"{settings.api_prefix}/auth/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.email == payload.email.lower())).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    membership = db.execute(
        select(OrganizationMember).where(OrganizationMember.user_id == user.id)
    ).scalars().first()
    if not membership:
        raise HTTPException(status_code=403, detail="No active organization membership found.")
    org = db.get(Organization, membership.organization_id)
    token = create_access_token(user.id, org.id, membership.role)
    return AuthResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        organization_id=org.id,
        organization_name=org.name,
        role=membership.role,
    )


@app.get(f"{settings.api_prefix}/auth/me")
def get_me(ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    user: User = ctx["user"]
    org = db.get(Organization, ctx["org_id"])
    return {
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "organization_id": ctx["org_id"],
        "organization_name": org.name if org else "",
        "role": ctx["role"],
    }


@app.post(f"{settings.api_prefix}/documents/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    ctx: dict = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    filename = Path(file.filename or "document.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_size_mb} MB limit.")
    if not data.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF file signature.")

    content_hash = hashlib.sha256(data).hexdigest()
    existing_doc = db.execute(
        select(Document).where(
            Document.organization_id == ctx["org_id"],
            Document.content_hash == content_hash,
            Document.deleted_at.is_(None),
        )
    ).scalar_one_or_none()
    if existing_doc:
        return {"id": existing_doc.id, "title": existing_doc.title, "status": existing_doc.status, "duplicate": True}

    storage_dir = Path(settings.upload_storage_dir) / ctx["org_id"]
    storage_dir.mkdir(parents=True, exist_ok=True)
    storage_key = f"{uuid.uuid4().hex}_{filename}"
    (storage_dir / storage_key).write_bytes(data)

    doc = Document(
        organization_id=ctx["org_id"],
        uploaded_by=ctx["user"].id,
        title=Path(filename).stem,
        filename=filename,
        storage_key=storage_key,
        mime_type="application/pdf",
        file_size_bytes=len(data),
        status="processing",
        content_hash=content_hash,
    )
    db.add(doc)
    db.flush()

    pages = extract_pdf_pages(data)
    doc.page_count = len(pages)
    chunks = chunk_pages(pages)
    for ch in chunks:
        chunk_row = DocumentChunk(
            organization_id=ctx["org_id"],
            document_id=doc.id,
            chunk_index=ch["chunk_index"],
            page_number=ch["page_number"],
            content=ch["content"],
            token_count=ch["token_count"],
        )
        db.add(chunk_row)
        db.flush()
        emb = Embedding(
            organization_id=ctx["org_id"],
            document_id=doc.id,
            chunk_id=chunk_row.id,
            model_name=settings.embedding_provider,
            vector=embed_text_local(ch["content"], settings.embedding_dim),
        )
        db.add(emb)

    doc.status = "ready" if chunks else "failed"
    if not chunks:
        doc.error_message = "No extractable text found (OCR required or empty PDF)."

    db.add(
        AuditLog(
            organization_id=ctx["org_id"],
            actor_user_id=ctx["user"].id,
            action="document.upload",
            resource_type="document",
            resource_id=doc.id,
            metadata_json={"filename": filename, "size": len(data)},
        )
    )
    db.commit()
    return {
        "id": doc.id,
        "title": doc.title,
        "filename": doc.filename,
        "page_count": doc.page_count,
        "chunk_count": len(chunks),
        "status": doc.status,
    }


@app.get(f"{settings.api_prefix}/documents")
def list_documents(ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    docs = db.execute(
        select(Document)
        .where(Document.organization_id == ctx["org_id"], Document.deleted_at.is_(None))
        .order_by(Document.created_at.desc())
    ).scalars().all()
    return [
        {
            "id": d.id,
            "title": d.title,
            "filename": d.filename,
            "file_size_bytes": d.file_size_bytes,
            "page_count": d.page_count,
            "status": d.status,
            "error_message": d.error_message,
            "created_at": d.created_at.isoformat(),
        }
        for d in docs
    ]


@app.delete(f"{settings.api_prefix}/documents/{{document_id}}")
def delete_document(document_id: str, ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    doc = db.execute(
        select(Document).where(Document.id == document_id, Document.organization_id == ctx["org_id"])
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    file_path = Path(settings.upload_storage_dir) / ctx["org_id"] / doc.storage_key
    if file_path.exists():
        file_path.unlink(missing_ok=True)
    db.delete(doc)
    db.commit()
    return {"deleted": True, "id": document_id}


@app.post(f"{settings.api_prefix}/ai/ask")
def ask_ai(payload: AskRequest, ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    query_vec = embed_text_local(payload.question, settings.embedding_dim)
    emb_query = (
        select(Embedding, DocumentChunk, Document)
        .join(DocumentChunk, Embedding.chunk_id == DocumentChunk.id)
        .join(Document, Embedding.document_id == Document.id)
        .where(Embedding.organization_id == ctx["org_id"], Document.deleted_at.is_(None))
    )
    if payload.document_ids:
        emb_query = emb_query.where(Document.id.in_(payload.document_ids))

    rows = db.execute(emb_query).all()
    scored = []
    for emb, chunk, doc in rows:
        score = cosine_similarity(query_vec, emb.vector)
        if score > 0:
            scored.append(
                {
                    "document_id": doc.id,
                    "title": doc.title,
                    "page_number": chunk.page_number,
                    "content": chunk.content,
                    "score": score,
                }
            )
    scored.sort(key=lambda item: item["score"], reverse=True)
    top_chunks = scored[: payload.top_k]

    answer, citations = generate_grounded_answer(
        payload.question,
        top_chunks,
        llm_provider=settings.llm_provider,
        gemini_api_key=settings.gemini_api_key,
    )

    conv = None
    if payload.conversation_id:
        conv = db.execute(
            select(Conversation).where(
                Conversation.id == payload.conversation_id,
                Conversation.organization_id == ctx["org_id"],
            )
        ).scalar_one_or_none()
    if not conv:
        conv = Conversation(
            organization_id=ctx["org_id"],
            user_id=ctx["user"].id,
            title=payload.question[:80],
        )
        db.add(conv)
        db.flush()

    db.add(
        Message(
            organization_id=ctx["org_id"],
            conversation_id=conv.id,
            role="user",
            content=payload.question,
        )
    )
    db.add(
        Message(
            organization_id=ctx["org_id"],
            conversation_id=conv.id,
            role="assistant",
            content=answer,
            citations_json=citations,
        )
    )
    db.add(
        UsageRecord(
            organization_id=ctx["org_id"],
            user_id=ctx["user"].id,
            metric_type="ai_query",
            quantity=1,
            period_month=datetime.now(timezone.utc).strftime("%Y-%m"),
        )
    )
    db.commit()
    return {"conversation_id": conv.id, "answer": answer, "citations": citations}


@app.get(f"{settings.api_prefix}/ai/conversations")
def list_conversations(ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    convs = db.execute(
        select(Conversation)
        .where(Conversation.organization_id == ctx["org_id"], Conversation.user_id == ctx["user"].id)
        .order_by(Conversation.updated_at.desc())
    ).scalars().all()
    return [
        {"id": c.id, "title": c.title, "created_at": c.created_at.isoformat()}
        for c in convs
    ]


@app.get(f"{settings.api_prefix}/ai/conversations/{{conversation_id}}")
def get_conversation(conversation_id: str, ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    conv = db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.organization_id == ctx["org_id"],
        )
    ).scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    msgs = db.execute(
        select(Message)
        .where(Message.conversation_id == conv.id, Message.organization_id == ctx["org_id"])
        .order_by(Message.created_at.asc())
    ).scalars().all()
    return {
        "id": conv.id,
        "title": conv.title,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "citations": m.citations_json or [],
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ],
    }


@app.get(f"{settings.api_prefix}/usage/summary")
def usage_summary(ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    doc_count = len(
        db.execute(
            select(Document.id).where(Document.organization_id == ctx["org_id"], Document.deleted_at.is_(None))
        ).all()
    )
    query_rows = db.execute(
        select(UsageRecord.quantity).where(
            UsageRecord.organization_id == ctx["org_id"],
            UsageRecord.period_month == month,
            UsageRecord.metric_type == "ai_query",
        )
    ).all()
    queries_used = sum(r[0] for r in query_rows)
    return {
        "period_month": month,
        "documents_indexed": doc_count,
        "queries_used": queries_used,
        "limits": {"starter_documents": 10, "starter_queries_per_month": 300},
    }


@app.get(f"{settings.api_prefix}/organizations")
def list_organizations(ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    memberships = db.execute(
        select(OrganizationMember, Organization)
        .join(Organization, OrganizationMember.organization_id == Organization.id)
        .where(OrganizationMember.user_id == ctx["user"].id)
    ).all()
    return [
        {"id": org.id, "name": org.name, "slug": org.slug, "plan_tier": org.plan_tier, "role": m.role}
        for m, org in memberships
    ]


@app.get(f"{settings.api_prefix}/organizations/{{org_id}}/members")
def list_org_members(org_id: str, ctx: dict = Depends(get_current_context), db: Session = Depends(get_db)):
    if org_id != ctx["org_id"]:
        raise HTTPException(status_code=403, detail="Cross-organization access denied.")
    rows = db.execute(
        select(OrganizationMember, User)
        .join(User, OrganizationMember.user_id == User.id)
        .where(OrganizationMember.organization_id == org_id)
    ).all()
    return [
        {"user_id": u.id, "full_name": u.full_name, "email": u.email, "role": m.role}
        for m, u in rows
    ]
