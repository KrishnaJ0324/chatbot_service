from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Document, Site
from ..schemas import DocumentOut
from ..services.parser import extract_text

router = APIRouter(prefix="/sites/{site_id}/docs", tags=["docs"])

MAX_BYTES = 1 * 1024 * 1024  # 1 MB raw


def _require_site(site_id: UUID, db: Session) -> Site:
    site = db.get(Site, site_id)
    if not site:
        raise HTTPException(404, "Site not found")
    return site


@router.post("", response_model=DocumentOut)
async def upload_doc(
    site_id: UUID, file: UploadFile = File(...), db: Session = Depends(get_db)
):
    _require_site(site_id, db)
    raw = await file.read()
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, f"File too large; max {MAX_BYTES} bytes.")
    text = extract_text(file, raw, settings.max_doc_chars)

    doc = Document(
        site_id=site_id,
        filename=file.filename or "untitled",
        mime_type=file.content_type or "application/octet-stream",
        content=text,
        char_count=len(text),
        is_active=True,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("", response_model=list[DocumentOut])
def list_docs(site_id: UUID, db: Session = Depends(get_db)):
    _require_site(site_id, db)
    rows = db.execute(
        select(Document)
        .where(Document.site_id == site_id)
        .order_by(Document.uploaded_at.desc())
    ).scalars().all()
    return rows


@router.delete("/{doc_id}")
def delete_doc(site_id: UUID, doc_id: int, db: Session = Depends(get_db)):
    _require_site(site_id, db)
    doc = db.get(Document, doc_id)
    if not doc or doc.site_id != site_id:
        raise HTTPException(404, "Document not found")
    doc.is_active = False
    db.commit()
    return {"ok": True, "id": doc_id}
