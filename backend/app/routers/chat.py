import uuid
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import ChatMessage, ChatSession, Document, Site
from ..schemas import ChatRequest, ChatResponse, HistoryOut, MessageOut
from ..services.claude import answer

router = APIRouter(prefix="/sites/{site_id}/chat", tags=["chat"])


def _require_site(site_id: UUID, db: Session) -> Site:
    site = db.get(Site, site_id)
    if not site:
        raise HTTPException(404, "Site not found")
    return site


def _load_active_doc_text(db: Session, site_id: UUID) -> str:
    rows = db.execute(
        select(Document.content)
        .where(Document.site_id == site_id, Document.is_active.is_(True))
        .order_by(Document.uploaded_at.asc())
    ).all()
    return "\n\n---\n\n".join(r[0] for r in rows)


@router.post("", response_model=ChatResponse)
def chat(
    site_id: UUID, req: ChatRequest, request: Request, db: Session = Depends(get_db)
):
    _require_site(site_id, db)

    if req.session_id is None:
        session = ChatSession(
            id=uuid.uuid4(),
            site_id=site_id,
            user_agent=request.headers.get("user-agent"),
            ip=request.client.host if request.client else None,
        )
        db.add(session)
        db.flush()
    else:
        session = db.get(ChatSession, req.session_id)
        if not session or session.site_id != site_id:
            raise HTTPException(404, "Session not found")

    n = settings.history_turns
    prior = (
        db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(n * 2)
        )
        .scalars()
        .all()
    )
    prior = list(reversed(prior))
    history = [{"role": m.role, "content": m.content} for m in prior]

    doc_text = _load_active_doc_text(db, site_id)
    reply = answer(doc_text, history, req.message)

    db.add(ChatMessage(session_id=session.id, role="user", content=req.message))
    db.add(ChatMessage(session_id=session.id, role="assistant", content=reply))
    db.commit()

    return ChatResponse(session_id=session.id, reply=reply)


@router.get("/{session_id}", response_model=HistoryOut)
def get_history(site_id: UUID, session_id: UUID, db: Session = Depends(get_db)):
    _require_site(site_id, db)
    session = db.get(ChatSession, session_id)
    if not session or session.site_id != site_id:
        raise HTTPException(404, "Session not found")
    msgs = (
        db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
        )
        .scalars()
        .all()
    )
    return HistoryOut(session_id=session_id, messages=[MessageOut.model_validate(m) for m in msgs])
