"""Authentication endpoints backed by Supabase Auth (GoTrue REST)."""

from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException, status

from app.config import settings
from app.schemas import AuthOut, LoginIn, RegisterIn

router = APIRouter(prefix="/auth", tags=["auth"])

_TIMEOUT = httpx.Timeout(20.0)


def _require_supabase() -> tuple[str, str]:
    if not settings.supabase_enabled:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Supabase is not configured. Set SUPABASE_URL and SUPABASE_KEY in backend/.env "
            "(see backend/.env.example and docs/supabase_setup.md).",
        )
    return settings.supabase_url.rstrip("/"), settings.supabase_key


def _headers() -> dict[str, str]:
    return {
        "apikey": settings.supabase_key,
        "Content-Type": "application/json",
    }


def _format_error(exc: httpx.HTTPStatusError) -> HTTPException:
    try:
        detail = exc.response.json().get("msg") or exc.response.json().get("error_description")
    except Exception:
        detail = exc.response.text
    code = exc.response.status_code
    status_code = status.HTTP_400_BAD_REQUEST if code >= 400 else status.HTTP_502_BAD_GATEWAY
    if code in (400, 401, 403, 422):
        status_code = status.HTTP_400_BAD_REQUEST
    return HTTPException(status_code, detail or "Authentication failed.")


@router.post("/register", response_model=AuthOut)
def register(payload: RegisterIn) -> AuthOut:
    base, _ = _require_supabase()
    body = {
        "email": payload.email,
        "password": payload.password,
        "data": {"full_name": payload.full_name} if payload.full_name else {},
    }
    with httpx.Client(timeout=_TIMEOUT) as client:
        try:
            resp = client.post(f"{base}/auth/v1/signup", json=body, headers=_headers())
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            # Supabase may return session only if auto-confirm is on
            raise _format_error(exc) from exc
        data = resp.json()

    token = (data.get("access_token") or data.get("session", {}).get("access_token") or "")
    user = data.get("user") or {}
    if not token:
        # Auto-confirm disabled: account created, user must confirm email first
        raise HTTPException(
            status.HTTP_201_CREATED,
            "Account created. Confirm your email, then sign in.",
        )
    return AuthOut(access_token=token, user={"id": user.get("id"), "email": user.get("email")})


@router.post("/login", response_model=AuthOut)
def login(payload: LoginIn) -> AuthOut:
    base, _ = _require_supabase()
    body = {"email": payload.email, "password": payload.password}
    with httpx.Client(timeout=_TIMEOUT) as client:
        try:
            resp = client.post(
                f"{base}/auth/v1/token?grant_type=password",
                json=body,
                headers=_headers(),
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise _format_error(exc) from exc
        data = resp.json()

    user = data.get("user") or {}
    return AuthOut(
        access_token=data["access_token"],
        user={"id": user.get("id"), "email": user.get("email")},
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout() -> None:
    """Client-side logout: the frontend discards its stored access token."""
    return None
