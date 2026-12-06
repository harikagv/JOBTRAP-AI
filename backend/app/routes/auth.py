"""Authentication routes: registration, login, and profile retrieval."""

from __future__ import annotations

import uuid
from fastapi import APIRouter, Depends, HTTPException, status

from app.database import get_db, utc_now_iso
from app.schemas.schemas import AuthResponse, UserLoginRequest, UserProfile, UserRegisterRequest
from app.utils.security import create_access_token, get_current_user, hash_password, verify_password


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegisterRequest) -> AuthResponse:
    db = get_db()
    users = db.get_collection("Users")
    normalized_email = payload.email.lower().strip()

    existing = users.find_one({"email": normalized_email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user_id = f"USR-{uuid.uuid4().hex[:10].upper()}"
    created_at = utc_now_iso()
    user_doc = {
        "user_id": user_id,
        "full_name": payload.full_name.strip(),
        "email": normalized_email,
        "password_hash": hash_password(payload.password),
        "role": payload.role.strip() or "student",
        "institution": payload.institution.strip(),
        "created_at": created_at,
    }
    users.insert_one(user_doc)

    token = create_access_token({"sub": user_id, "email": normalized_email})
    return AuthResponse(
        access_token=token,
        user=UserProfile(
            user_id=user_id,
            full_name=user_doc["full_name"],
            email=normalized_email,
            role=user_doc["role"],
            institution=user_doc["institution"],
            created_at=created_at,
        ),
    )


@router.post("/login", response_model=AuthResponse)
def login_user(payload: UserLoginRequest) -> AuthResponse:
    db = get_db()
    users = db.get_collection("Users")
    normalized_email = payload.email.lower().strip()

    user = users.find_one({"email": normalized_email})
    if not user or not verify_password(payload.password, user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token({"sub": user["user_id"], "email": normalized_email})
    return AuthResponse(
        access_token=token,
        user=UserProfile(
            user_id=user["user_id"],
            full_name=user["full_name"],
            email=user["email"],
            role=user.get("role", "student"),
            institution=user.get("institution", ""),
            created_at=user.get("created_at", utc_now_iso()),
        ),
    )


@router.get("/me", response_model=UserProfile)
def get_profile(current_user: dict = Depends(get_current_user)) -> UserProfile:
    return UserProfile(**current_user)
