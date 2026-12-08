"""POST /api/identify - single-image animal identification (SDD 5.2, 7.5, Fig 5-2).

Guests receive a result and nothing is stored. Authenticated users additionally get
the scan recorded in scan_history, with the image kept in PRIVATE_UPLOAD_DIR.
"""
import io
import logging
import os
import sys
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy import text
from sqlalchemy.orm import Session

from authentication.security import optional_user
from database import get_db
from scan_history.service import record_scan

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

logger = logging.getLogger("wildpedia")

router = APIRouter(prefix="/api/identify", tags=["Animal Identification"])

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PIXELS = 25_000_000
DEFAULT_THRESHOLD = 0.60
ALLOWED_FORMATS = {"JPEG": ".jpg", "PNG": ".png"}  # SDD 3.2: JPEG or PNG only


def confidence_threshold():
    """Configurable via CONFIDENCE_THRESHOLD (0-1); falls back to 0.60 if unset/invalid."""
    raw = os.getenv("CONFIDENCE_THRESHOLD")
    if raw is None or not raw.strip():
        return DEFAULT_THRESHOLD
    try:
        value = float(raw)
    except ValueError:
        value = -1
    if not 0 <= value <= 1:
        logger.warning("Ignoring invalid CONFIDENCE_THRESHOLD; using %s", DEFAULT_THRESHOLD)
        return DEFAULT_THRESHOLD
    return value


@lru_cache(maxsize=1)
def get_classifier():
    # Imported here so the API still starts (encyclopedia, accounts) when PyTorch or the
    # model file is missing. A failed load is not cached, so it is retried on the next request.
    from ai_model.setup_model import MODEL_DIR, model_resource, verify
    resource = model_resource()
    if not verify(MODEL_DIR / resource["name"], resource):
        raise FileNotFoundError(
            "Missing or invalid trained checkpoint. From the repository root run: "
            "python ai_model/setup_model.py, then python ai_model/check_model.py "
            "using the same Python environment as the backend."
        )
    from ai_model.classifier import AnimalClassifier
    return AnimalClassifier(threshold=confidence_threshold())


def private_upload_dir():
    # Must resolve exactly as scan_history/router.py does when serving the image back.
    default = Path(__file__).resolve().parents[1] / "private_uploads"
    return Path(os.getenv("PRIVATE_UPLOAD_DIR", str(default))).resolve()


def validate_image(contents):
    """Return the image format ("JPEG" or "PNG"), or raise 400 / 413 / 415."""
    if not contents:
        raise HTTPException(status_code=400, detail="Empty image file")
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Image exceeds 10 MB")
    try:
        with Image.open(io.BytesIO(contents)) as img:
            image_format = img.format
            if image_format not in ALLOWED_FORMATS:
                raise HTTPException(status_code=415, detail="Unsupported image format. Use JPEG or PNG.")
            if img.width * img.height > MAX_PIXELS:
                raise HTTPException(status_code=413, detail="Image dimensions are too large")
            img.verify()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Invalid image file")
    return image_format


def classify(contents):
    """Run the model. Any AI failure becomes a 503 for this endpoint only (SDD 7.6)."""
    try:
        with Image.open(io.BytesIO(contents)) as img:
            return get_classifier().predict(img.convert("RGB"))
    except Exception:
        logger.exception("Animal identification model failed")
        raise HTTPException(
            status_code=503,
            detail="Animal identification is temporarily unavailable. "
                   "The encyclopedia and account features are not affected.",
        )


def save_scan(db, user, contents, image_format, species_id, confidence, status):
    """Store the image and the history row together; remove the image if anything fails."""
    root = private_upload_dir()
    filename = f"{uuid4()}{ALLOWED_FORMATS[image_format]}"
    path = root / filename
    try:
        root.mkdir(parents=True, exist_ok=True)
        with open(path, "xb") as stored:
            stored.write(contents)
        scan_id = record_scan(db, user=user, image_ref=filename, species_id=species_id,
                              confidence=confidence, status=status)
        db.commit()
        return scan_id
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise


@router.post("")
def identify_animal(
    file: UploadFile = File(...),
    user=Depends(optional_user),
    db: Session = Depends(get_db),
):
    contents = file.file.read(MAX_FILE_SIZE + 1)
    image_format = validate_image(contents)

    result = classify(contents)
    result["species"] = None

    species = None
    if not result["recognized"]:
        result["message"] = "Low confidence. Please upload a clearer image."
    else:
        animal_name = result["animal"].replace("_", " ")
        species = db.execute(
            text("SELECT * FROM species WHERE LOWER(common_name) = LOWER(:name)"),
            {"name": animal_name},
        ).mappings().first()
        if species is not None:
            result["species"] = dict(species)
            result["message"] = "Animal identified successfully."
        else:
            result["message"] = "Prediction available, but species information was not found."

    # Guests are never stored. A recognized label with no species row cannot satisfy the
    # scan_history constraints, so it is returned but not recorded.
    recordable = user is not None and (species is not None or not result["recognized"])
    if user is not None and not recordable:
        logger.warning("Recognized label %r has no species record; scan not saved", result["animal"])
        result["save_warning"] = "This animal is missing from the encyclopedia, so the scan could not be saved."
    if recordable:
        try:
            # The model reports a percentage (0-100); scan_history stores a fraction (0-1).
            scan_id = save_scan(
                db, user, contents, image_format,
                species["species_id"] if species is not None else None,
                round(result["confidence"] / 100, 4),
                result["status"],
            )
            result["scan_id"] = str(scan_id)
        except Exception:
            # SDD 7.6 / 8.4: the identification stays visible and the user is told.
            logger.error("Scan could not be saved to history")
            result["save_warning"] = ("Your result is shown below, but it could not be "
                                      "saved to your scan history.")
    return result
