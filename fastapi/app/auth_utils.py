"""
Authentication utilities – password hashing, JWT creation & verification.
"""

import os
from datetime import datetime, timedelta, timezone
import bcrypt
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.models import AuthToken

# ── Password hashing (bcrypt) ───────────────────────────────────────


def hash_password(plain_password: str) -> str:
    """Return a bcrypt hash of the given password."""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compare a plain-text password against a bcrypt hash."""
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


# ── JWT configuration ────────────────────────────────────────────────
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> tuple[str, datetime]:
    """
    Create a signed JWT.
    Returns (token_string, expiry_datetime).
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token, expire


def decode_access_token(token: str) -> dict | None:
    """
    Decode and validate a JWT.
    Returns the payload dict or None if invalid / expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


# ── Token persistence helpers ────────────────────────────────────────
def store_token(db: Session, user_id: int, token: str, expires_at: datetime) -> AuthToken:
    """Persist a token row in auth_tokens."""
    db_token = AuthToken(user_id=user_id, token=token, expires_at=expires_at)
    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    return db_token


def verify_token_in_db(db: Session, token: str) -> AuthToken | None:
    """
    Look up a token in auth_tokens.
    Returns the AuthToken row if it exists and hasn't expired, else None.
    """
    db_token = db.query(AuthToken).filter(AuthToken.token == token).first()
    if db_token is None:
        return None
    if db_token.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        # expired – clean up
        db.delete(db_token)
        db.commit()
        return None
    return db_token


def revoke_token(db: Session, token: str) -> bool:
    """Delete a token (logout). Returns True if a row was removed."""
    db_token = db.query(AuthToken).filter(AuthToken.token == token).first()
    if db_token:
        db.delete(db_token)
        db.commit()
        return True
    return False
