import io

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader

ALLOWED_EXT = {"txt", "md", "pdf"}


def _ext(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def extract_text(file: UploadFile, raw: bytes, max_chars: int) -> str:
    ext = _ext(file.filename or "")
    if ext not in ALLOWED_EXT:
        raise HTTPException(415, f"Unsupported file type: .{ext}. Allowed: txt, md, pdf")

    if ext in ("txt", "md"):
        try:
            text = raw.decode("utf-8", errors="replace")
        except Exception as e:
            raise HTTPException(400, f"Failed to read text file: {e}")
    else:
        try:
            reader = PdfReader(io.BytesIO(raw))
            text = "\n\n".join((page.extract_text() or "") for page in reader.pages)
        except Exception as e:
            raise HTTPException(400, f"Failed to parse PDF: {e}")

    text = text.strip()
    if not text:
        raise HTTPException(400, "Document appears empty after extraction.")
    if len(text) > max_chars:
        text = text[:max_chars]
    return text
