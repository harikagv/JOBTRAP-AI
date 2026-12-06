"""Security utilities: bcrypt password hashing, JWT authentication, and safe URL validation."""

from __future__ import annotations

import ipaddress
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings
from app.database import get_db


security_scheme = HTTPBearer(auto_error=False)

ALLOWED_URL_SCHEMES = {"http", "https"}
BLOCKED_SCHEMES = {"javascript", "data", "vbscript", "file", "ftp", "gopher"}
LOCAL_HOSTNAMES = {"localhost", "localhost.localdomain", "127.0.0.1", "0.0.0.0", "::1"}
INTERNAL_SUFFIXES = (".local", ".internal", ".localhost", ".lan", ".home", ".corp")


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def create_access_token(data: Dict[str, Any], expires_minutes: Optional[int] = None) -> str:
    settings = get_settings()
    to_encode = data.copy()
    expire_delta = timedelta(minutes=expires_minutes or settings.access_token_expire_minutes)
    to_encode["exp"] = datetime.now(timezone.utc) + expire_delta
    return jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> Dict[str, Any]:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired. Please log in again.",
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
        ) from exc


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
) -> Dict[str, Any]:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    payload = decode_access_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication payload.",
        )
    db = get_db()
    user = db.get_collection("Users").find_one({"user_id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found.",
        )
    return {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "role": user.get("role", "student"),
        "institution": user.get("institution", ""),
        "created_at": user.get("created_at"),
    }


def validate_safe_url(raw_url: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Validate and normalize a URL strictly for static inspection.
    Never performs network requests or accesses private/internal addresses.

    Returns (is_safe, normalized_url_or_None, error_message_or_None).
    """
    if not raw_url or not raw_url.strip():
        return False, None, "URL cannot be empty."

    candidate = raw_url.strip()
    if any(ch in candidate for ch in ("\n", "\r", "\x00")):
        return False, None, "URL contains invalid control characters."

    # Check explicit dangerous schemes first
    scheme_match = re.match(r"^([a-zA-Z][a-zA-Z0-9+.-]*):", candidate)
    if scheme_match:
        scheme = scheme_match.group(1).lower()
        if scheme in BLOCKED_SCHEMES or scheme not in ALLOWED_URL_SCHEMES:
            return False, None, f"Unsafe or unsupported URL scheme '{scheme}'. Only http and https are permitted."
    else:
        candidate = f"https://{candidate}"

    parsed = urlparse(candidate)
    if parsed.scheme.lower() not in ALLOWED_URL_SCHEMES:
        return False, None, "Only http and https URLs are permitted."

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        return False, None, "URL does not contain a valid hostname."

    if hostname in LOCAL_HOSTNAMES or hostname.endswith(INTERNAL_SUFFIXES):
        return (
            False,
            None,
            "Access to localhost or internal network hostnames is blocked for security.",
        )

    # Reject private, loopback, link-local, multicast, or reserved IP literals
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            return (
                False,
                None,
                "Private, loopback, link-local, or reserved IP addresses are blocked for security.",
            )
    except ValueError:
        # Not an IP literal; verify it looks like a hostname with valid chars
        if not re.match(r"^[a-z0-9.-]+$", hostname):
            return False, None, "Hostname contains invalid characters."

    return True, candidate, None
