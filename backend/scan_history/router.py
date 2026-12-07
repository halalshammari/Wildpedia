import os
from pathlib import Path
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from authentication.security import current_user
from database import get_db
from scan_history.service import IMAGE_NAME

router = APIRouter(prefix="/api/history", tags=["Scan history"])
QUERY = """
    SELECT h.*, s.common_name, s.risk_level FROM scan_history h
    LEFT JOIN species s ON s.species_id = h.species_id
    WHERE h.user_id = :user_id
"""


def present(row):
    result = dict(row)
    result.pop("image_ref")
    result["image_url"] = f"/api/history/{row['scan_id']}/image"
    return result


def owned_scan(db, user_id, scan_id):
    row = db.execute(text(QUERY + " AND h.scan_id = :scan_id"),
                     {"user_id": user_id, "scan_id": scan_id}).mappings().first()
    if row is None:
        raise HTTPException(404, "Scan not found.")
    return row


@router.get("")
def history(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0),
            user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.execute(text(QUERY + " ORDER BY h.scanned_at DESC, h.scan_id DESC LIMIT :limit OFFSET :offset"),
                      {"user_id": user["user_id"], "limit": limit, "offset": offset}).mappings().all()
    return [present(row) for row in rows]


@router.get("/{scan_id}")
def detail(scan_id: UUID, user=Depends(current_user), db: Session = Depends(get_db)):
    return present(owned_scan(db, user["user_id"], scan_id))


@router.get("/{scan_id}/image")
def image(scan_id: UUID, user=Depends(current_user), db: Session = Depends(get_db)):
    row = owned_scan(db, user["user_id"], scan_id)
    name = row["image_ref"]
    if not IMAGE_NAME.fullmatch(name):
        raise HTTPException(404, "Stored image unavailable.")
    root = Path(os.getenv("PRIVATE_UPLOAD_DIR", str(Path(__file__).resolve().parents[1] / "private_uploads"))).resolve()
    path = (root / name).resolve()
    if path.parent != root or not path.is_file():
        raise HTTPException(404, "Stored image unavailable.")
    return FileResponse(path, media_type="image/png" if name.endswith(".png") else "image/jpeg",
                        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})
