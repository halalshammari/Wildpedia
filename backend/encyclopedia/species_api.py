
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from uuid import UUID
from database import get_db
from authentication.security import optional_user

router = APIRouter(
    prefix="/api/species",
    tags=["Animal Encyclopedia"],
    dependencies=[Depends(optional_user)]
)


@router.get("")
def get_species(
    name: Optional[str] = None,
    habitat: Optional[str] = None,
    conservation_status: Optional[str] = None,
    risk_level: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = "SELECT * FROM species WHERE 1=1"
    params = {}

    if name:
        query += " AND common_name ILIKE :name"
        params["name"] = f"%{name}%"

    if habitat:
        query += " AND habitat ILIKE :habitat"
        params["habitat"] = f"%{habitat}%"

    if conservation_status:
        query += " AND conservation_status ILIKE :status"
        params["status"] = conservation_status

    if risk_level:
        query += " AND risk_level ILIKE :risk"
        params["risk"] = risk_level

    query += " ORDER BY common_name"

    results = db.execute(
        text(query), params
    ).mappings().all()

    return [dict(row) for row in results]


@router.get("/{id}")
def get_species_details(
    id: UUID,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text(
            "SELECT * FROM species "
            "WHERE species_id = :id"
        ),
        {"id": id}
    ).mappings().first()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found"
        )

    return dict(result)
