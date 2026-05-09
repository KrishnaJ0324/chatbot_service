from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse, Response

router = APIRouter(tags=["pages"])

STATIC_DIR = Path(__file__).resolve().parent.parent.parent / "static"


@router.get("/widget.js")
def widget_js():
    return FileResponse(
        STATIC_DIR / "widget.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-store", "Access-Control-Allow-Origin": "*"},
    )


@router.get("/", response_class=HTMLResponse)
def landing():
    return Response((STATIC_DIR / "landing.html").read_text(encoding="utf-8"), media_type="text/html")


@router.get("/admin", response_class=HTMLResponse)
def admin_page():
    return Response((STATIC_DIR / "admin.html").read_text(encoding="utf-8"), media_type="text/html")
