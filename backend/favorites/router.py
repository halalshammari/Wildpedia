from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from authentication.security import current_user
from database import get_db

router = APIRouter(prefix="/api/favorites", tags=["Favorites"])


class Favorite(BaseModel):
    species_id: UUID


@router.get("")
def favorites(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT s.*, f.created_at AS saved_at FROM favorites f
        JOIN species s ON s.species_id = f.species_id
        WHERE f.user_id = :user_id ORDER BY f.created_at DESC, f.favorite_id DESC
    """), {"user_id": user["user_id"]}).mappings().all()
    return [dict(row) for row in rows]


@router.post("")
def add_favorite(data: Favorite, user=Depends(current_user), db: Session = Depends(get_db)):
    # Hold a key-share lock until insertion; a concurrent species deletion must wait.
    exists = db.execute(text("SELECT species_id FROM species WHERE species_id = :id FOR KEY SHARE"),
                        {"id": data.species_id}).first()
    if not exists:
        raise HTTPException(404, "Animal not found.")
    db.execute(text("""
        INSERT INTO favorites (user_id, species_id) VALUES (:user_id, :species_id)
        ON CONFLICT (user_id, species_id) DO NOTHING
    """), {"user_id": user["user_id"], "species_id": data.species_id})
    db.commit()
    return {"species_id": data.species_id, "saved": True}


@router.delete("/{species_id}", status_code=204)
def remove_favorite(species_id: UUID, user=Depends(current_user), db: Session = Depends(get_db)):
    db.execute(text("DELETE FROM favorites WHERE user_id = :user_id AND species_id = :species_id"),
               {"user_id": user["user_id"], "species_id": species_id})
    db.commit()
