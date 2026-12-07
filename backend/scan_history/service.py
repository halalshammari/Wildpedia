"""Internal integration point for Student 1; clients cannot submit fabricated results."""
import math
import re
from uuid import UUID
from sqlalchemy import text

IMAGE_NAME = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.(?:jpg|png)")


def record_scan(db, *, user, image_ref, species_id, confidence, status):
    """Insert after classification. Caller commits with its classification transaction.

    user comes from optional_user, never request JSON. For guests this is a no-op.
    image_ref is a server-generated UUID filename in PRIVATE_UPLOAD_DIR.
    Student 1 validates and stores the image before calling this function.
    """
    if user is None:
        return None
    if not IMAGE_NAME.fullmatch(image_ref):
        raise ValueError("Use a server-generated UUID .jpg or .png filename.")
    if status not in ("recognized", "low_confidence"):
        raise ValueError("Unsupported scan status.")
    if (status == "recognized") != (species_id is not None):
        raise ValueError("Only recognized scans have a species ID.")
    if confidence is not None and (not math.isfinite(confidence) or not 0 <= confidence <= 1):
        raise ValueError("Confidence must be between zero and one.")
    return db.execute(text("""
        INSERT INTO scan_history (user_id, species_id, image_ref, confidence, status)
        VALUES (:user_id, :species_id, :image_ref, :confidence, :status)
        RETURNING scan_id
    """), {"user_id": user["user_id"], "species_id": UUID(str(species_id)) if species_id else None,
             "image_ref": image_ref, "confidence": confidence, "status": status}).scalar_one()
