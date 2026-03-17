"""
Auth router – signup, login, token-verify, and logout endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session

from app.db_config import get_db
from app.models import User
from app.schemas import UserSignup, UserLogin, UserResponse, TokenResponse
from app.auth_utils import (
    hash_password,
    verify_password,
    create_access_token,
    store_token,
    verify_token_in_db,
    decode_access_token,
    revoke_token,
)

router = APIRouter(prefix="/auth", tags=["auth"])


# ── Dependency: extract current user from Bearer token ───────────────
def get_current_user(
    authorization: str = Header(..., description="Bearer <token>"),
    db: Session = Depends(get_db),
) -> User:
    """
    Validate the Authorization header and return the authenticated User.
    Use as a dependency on protected routes.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")

    token = authorization.split(" ", 1)[1]

    # verify token exists in DB and is not expired
    db_token = verify_token_in_db(db, token)
    if db_token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired or invalid")

    # decode JWT payload
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired or invalid")

    user = db.query(User).filter(User.id == payload.get("user_id")).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

    return user


# ── POST /auth/signup ────────────────────────────────────────────────
@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: UserSignup, db: Session = Depends(get_db)):
    """Register a new user."""
    # check duplicate username
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")

    # check duplicate email
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
    username=payload.username,
    email=payload.email,
    hashed_password=hash_password(payload.password),
    full_name=payload.full_name,
    is_active=True,  # Add this line explicitly
    is_admin=(payload.username == "admin")
)

    
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ── POST /auth/login ─────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Authenticate and return a JWT + user info."""
    user = db.query(User).filter(User.username == payload.username).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    token_str, expires_at = create_access_token(data={"user_id": user.id, "username": user.username, "is_admin": user.is_admin})

    # persist token in auth_tokens table
    store_token(db, user_id=user.id, token=token_str, expires_at=expires_at)

    return TokenResponse(
        access_token=token_str,
        expires_at=expires_at,
        user=UserResponse.model_validate(user),
    )


# ── GET /auth/verify ─────────────────────────────────────────────────
@router.get("/verify", response_model=UserResponse)
def verify(current_user: User = Depends(get_current_user)):
    """Verify the token and return the authenticated user's details."""
    return current_user


# ── POST /auth/logout ────────────────────────────────────────────────
@router.post("/logout")
def logout(
    authorization: str = Header(...),
    db: Session = Depends(get_db),
):
    """Revoke the current token (logout)."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid authorization header")

    token = authorization.split(" ", 1)[1]
    revoked = revoke_token(db, token)
    if not revoked:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token not found")

    return {"detail": "Successfully logged out"}
