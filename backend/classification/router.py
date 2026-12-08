from pathlib import Path
from functools import lru_cache
import tempfile

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from PIL import Image, UnidentifiedImageError

from database import get_db
from authentication.security import optional_user

import sys

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai_model.classifier import AnimalClassifier


router = APIRouter(
    prefix="/api/classification",
    tags=["Animal Classification"],
    dependencies=[Depends(optional_user)]
)

MAX_FILE_SIZE = 10 * 1024 * 1024


@lru_cache(maxsize=1)
def get_classifier():
    return AnimalClassifier(threshold=0.60)


@router.post("/predict")
def predict_animal(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    contents = file.file.read(MAX_FILE_SIZE + 1)

    if not contents:
        raise HTTPException(status_code=400, detail="Empty image file")

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Image exceeds 10 MB")

    try:
        with Image.open(__import__("io").BytesIO(contents)) as img:
            if img.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(status_code=415, detail="Unsupported image format")

            if img.width * img.height > 25000000:
                raise HTTPException(status_code=413, detail="Image dimensions are too large")

            img.verify()

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Invalid image file")

    suffix = ".jpg"
    if file.filename:
        ext = Path(file.filename).suffix.lower()
        if ext in {".jpg", ".jpeg", ".png", ".webp"}:
            suffix = ext

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            temp.write(contents)
            temp_path = Path(temp.name)

        result = get_classifier().predict(str(temp_path))

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()

    result["species"] = None

    if not result["recognized"]:
        result["message"] = "Low confidence. Please upload a clearer image."
        return result

    animal_name = result["animal"].replace("_", " ")

    species = db.execute(
        text(
            "SELECT * FROM species "
            "WHERE LOWER(common_name) = LOWER(:name)"
        ),
        {"name": animal_name}
    ).mappings().first()

    if species is not None:
        result["species"] = dict(species)
        result["message"] = "Animal identified successfully."
    else:
        result["message"] = (
            "Prediction available, but species information was not found."
        )

    return result
