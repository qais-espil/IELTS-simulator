from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

try:
    from .auth_service import (
        AccessDenied,
        AuthError,
        account_payload,
        authorize_session,
        consume_desktop_login_request,
        create_desktop_login_request,
        create_user,
        get_user_progress,
        login,
        record_skill_completion,
        record_use,
        request_email_verification,
        revoke_session,
        validate_session,
    )
except ImportError:  # pragma: no cover - supports uvicorn api_server:app from auth_portal
    from auth_service import (
        AccessDenied,
        AuthError,
        account_payload,
        authorize_session,
        consume_desktop_login_request,
        create_desktop_login_request,
        create_user,
        get_user_progress,
        login,
        record_skill_completion,
        record_use,
        request_email_verification,
        revoke_session,
        validate_session,
    )


app = FastAPI(title="IELTS Auth API", version="0.2.0")


class EmailVerificationRequest(BaseModel):
    email: str


class LoginRequest(BaseModel):
    email: str
    password: str


class SignupRequest(LoginRequest):
    full_name: str = ""
    verification_code: str


class UsageRequest(BaseModel):
    action: str = "ielts_app_launch"
    metadata: dict[str, Any] = Field(default_factory=dict)


class DesktopLoginConsumeRequest(UsageRequest):
    request_id: str
    consume_use: bool = True


class SkillCompletionRequest(BaseModel):
    book_number: int = 16
    test_number: int
    skill: str
    metadata: dict[str, Any] = Field(default_factory=dict)


def _http_error(exc: Exception) -> HTTPException:
    if isinstance(exc, AccessDenied):
        return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    if isinstance(exc, AuthError):
        return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))
    return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unexpected auth error.")


def bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token.")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer token.")
    return token.strip()


def _session_response(token: str) -> dict[str, Any]:
    account = authorize_session(token)
    return {
        "token": token,
        "account": account,
        "expires_at": account["expires_at"],
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/request-email-verification")
def request_email_verification_route(request: EmailVerificationRequest) -> dict[str, Any]:
    try:
        return request_email_verification(request.email)
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.post("/auth/signup")
def signup(request: SignupRequest) -> dict[str, Any]:
    try:
        user = create_user(
            request.email,
            request.password,
            request.full_name,
            verification_code=request.verification_code,
            require_email_verification=True,
        )
        session = login(user.email, request.password)
        return _session_response(session.token)
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.post("/auth/login")
def login_route(request: LoginRequest) -> dict[str, Any]:
    try:
        session = login(request.email, request.password)
        return _session_response(session.token)
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.get("/auth/session")
def session_route(token: str = Depends(bearer_token)) -> dict[str, Any]:
    try:
        return {"account": authorize_session(token)}
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.post("/auth/logout")
def logout_route(token: str = Depends(bearer_token)) -> dict[str, str]:
    revoke_session(token)
    return {"status": "logged_out"}


@app.post("/desktop-login/create")
def desktop_login_create_route() -> dict[str, Any]:
    try:
        return create_desktop_login_request()
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.post("/desktop-login/consume")
def desktop_login_consume_route(request: DesktopLoginConsumeRequest) -> dict[str, Any]:
    try:
        return consume_desktop_login_request(
            request.request_id,
            action=request.action,
            metadata=request.metadata,
            consume_use=request.consume_use,
        )
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.post("/usage/consume")
def usage_consume_route(request: UsageRequest, token: str = Depends(bearer_token)) -> dict[str, Any]:
    try:
        record_use(token, action=request.action, metadata=request.metadata)
        return {"account": authorize_session(token)}
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc

@app.get("/progress")
def progress_route(token: str = Depends(bearer_token)) -> dict[str, Any]:
    try:
        session = validate_session(token)
        return {"progress": get_user_progress(session.user.id)}
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc


@app.post("/progress/complete-skill")
def complete_skill_route(
    request: SkillCompletionRequest,
    token: str = Depends(bearer_token),
) -> dict[str, Any]:
    try:
        session = validate_session(token)
        progress = record_skill_completion(
            session.user.id,
            request.book_number,
            request.test_number,
            request.skill,
            metadata=request.metadata,
        )
        return {"progress": progress}
    except (AuthError, AccessDenied) as exc:
        raise _http_error(exc) from exc

