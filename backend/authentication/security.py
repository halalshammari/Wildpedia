"""Password hashing and revocable JWT sessions using the existing sessions table."""
import os
from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db

password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash("not-a-real-account-password")
bearer = HTTPBearer(auto_error=False)
ISSUER = "wildpedia"
AUDIENCE = "wildpedia-web"


def secret_key():
    key = os.getenv("JWT_SECRET", "")
    if len(key.encode()) < 32:
        raise HTTPException(503, "Account services are not configured yet.")
    return key


def issue_token(user_id, token_id, expires):
    return jwt.encode({"sub": str(user_id), "jti": token_id,
                       "iat": datetime.now(timezone.utc), "exp": expires,
                       "iss": ISSUER, "aud": AUDIENCE}, secret_key(), algorithm="HS256")


def unauthorized():
    return HTTPException(401, "Please log in again.", headers={"WWW-Authenticate": "Bearer"})


def optional_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                  db: Session = Depends(get_db)):
    if credentials is None:
        return None
    try:
        claims = jwt.decode(credentials.credentials, secret_key(), algorithms=["HS256"],
                            audience=AUDIENCE, issuer=ISSUER,
                            options={"require": ["sub", "jti", "iat", "exp"]})
        user_id = UUID(claims["sub"])
        token_id = str(UUID(claims["jti"]))
    except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
        raise unauthorized()
    # A single guarded UPDATE checks expiry/revocation and records real API activity.
    # No background polling refreshes an idle session.
    user = db.execute(text("""
        UPDATE sessions AS s SET last_activity_at = NOW()
        FROM users AS u
        WHERE s.user_id = u.user_id AND s.user_id = :user_id
          AND s.token_id = :token_id AND NOT s.is_revoked
          AND s.expires_at > NOW()
          AND s.last_activity_at > NOW() - INTERVAL '60 minutes'
        RETURNING u.user_id, u.username, u.email, s.token_id
    """), {"user_id": user_id, "token_id": token_id}).mappings().first()
    db.commit()
    if user is None:
        raise unauthorized()
    return dict(user)


def current_user(user=Depends(optional_user)):
    if user is None:
        raise unauthorized()
    return user


def session_expiry():
    # An absolute cap is additional to the required 60-minute inactivity timeout.
    return datetime.now(timezone.utc) + timedelta(hours=24)
