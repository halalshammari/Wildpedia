from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from authentication.security import (current_user, password_hasher, DUMMY_HASH,
                                     issue_token, secret_key, session_expiry)

router = APIRouter(prefix="/api/auth", tags=["Accounts"])


class Login(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("username")
    @classmethod
    def username_valid(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Enter a username.")
        return value


class Registration(Login):
    email: EmailStr = Field(max_length=255)

    @field_validator("password")
    @classmethod
    def strong_password(cls, value):
        if len(value) < 8 or not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
            raise ValueError("Use at least 8 characters, including a letter and a number.")
        return value


@router.post("/register", status_code=201)
def register(data: Registration, db: Session = Depends(get_db)):
    secret_key()
    try:
        row = db.execute(text("""
            INSERT INTO users (username, email, password_hash)
            VALUES (:username, :email, :password_hash)
            RETURNING user_id, username, email
        """), {"username": data.username, "email": str(data.email).lower(),
                 "password_hash": password_hasher.hash(data.password)}).mappings().one()
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "That username or email is already registered.")
    return dict(row)


@router.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
    secret_key()
    # Serialize attempts per account so concurrent failures cannot bypass lockout.
    user = db.execute(text("SELECT * FROM users WHERE username = :name FOR UPDATE"),
                      {"name": data.username}).mappings().first()
    now = datetime.now(timezone.utc)
    if user and user["locked_until"] and user["locked_until"] > now:
        raise HTTPException(429, "Too many failed attempts. Try again after 15 minutes.")
    valid = password_hasher.verify(data.password, user["password_hash"] if user else DUMMY_HASH)
    if not user or not valid:
        if user:
            failures = (0 if user["locked_until"] else user["failed_attempts"]) + 1
            db.execute(text("""
                UPDATE users SET failed_attempts = :failures,
                  locked_until = CASE WHEN :failures >= 5 THEN NOW() + INTERVAL '15 minutes' ELSE NULL END
                WHERE user_id = :id
            """), {"failures": failures, "id": user["user_id"]})
            db.commit()
            if failures >= 5:
                raise HTTPException(429, "Too many failed attempts. Try again after 15 minutes.")
        raise HTTPException(401, "Incorrect username or password.")
    token_id = str(uuid4())
    expires = session_expiry()
    token = issue_token(user["user_id"], token_id, expires)
    db.execute(text("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE user_id = :id"),
               {"id": user["user_id"]})
    db.execute(text("""
        INSERT INTO sessions (user_id, token_id, last_activity_at, expires_at)
        VALUES (:id, :token_id, NOW(), :expires)
    """), {"id": user["user_id"], "token_id": token_id, "expires": expires})
    db.commit()
    return {"access_token": token, "token_type": "bearer",
            "user": {k: user[k] for k in ("user_id", "username", "email")}}


@router.get("/me")
def me(user=Depends(current_user)):
    return {k: user[k] for k in ("user_id", "username", "email")}


@router.post("/logout", status_code=204)
def logout(user=Depends(current_user), db: Session = Depends(get_db)):
    db.execute(text("UPDATE sessions SET is_revoked = TRUE WHERE token_id = :token_id"),
               {"token_id": user["token_id"]})
    db.commit()
