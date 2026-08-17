from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

try:
    from .auth_service import AccessDenied, AuthError
except ImportError:  # pragma: no cover - supports running from auth_portal directly
    from auth_service import AccessDenied, AuthError


DEFAULT_TIMEOUT_SECONDS = 10


def get_api_url() -> str:
    return os.environ.get("IELTS_AUTH_API_URL", "").strip().rstrip("/")


class AuthApiClient:
    def __init__(self, base_url: str | None = None, timeout: int = DEFAULT_TIMEOUT_SECONDS):
        self.base_url = (base_url or get_api_url()).strip().rstrip("/")
        self.timeout = timeout
        if not self.base_url:
            raise AuthError("IELTS_AUTH_API_URL is not configured.")

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        token: str | None = None,
    ) -> dict[str, Any]:
        data = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if token:
            headers["Authorization"] = f"Bearer {token.strip()}"

        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers=headers,
            method=method,
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw_body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            message = self._error_message(exc)
            if exc.code == 403:
                raise AccessDenied(message) from exc
            raise AuthError(message) from exc
        except urllib.error.URLError as exc:
            raise AuthError(f"Could not reach auth server: {exc.reason}") from exc

        if not raw_body:
            return {}
        try:
            parsed = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise AuthError("Auth server returned an invalid response.") from exc
        if not isinstance(parsed, dict):
            raise AuthError("Auth server returned an unexpected response.")
        return parsed

    @staticmethod
    def _error_message(exc: urllib.error.HTTPError) -> str:
        try:
            raw_body = exc.read().decode("utf-8")
            parsed = json.loads(raw_body) if raw_body else {}
        except Exception:
            parsed = {}

        detail = parsed.get("detail") if isinstance(parsed, dict) else None
        if isinstance(detail, str) and detail.strip():
            return detail.strip()
        return f"Auth server rejected the request with HTTP {exc.code}."

    def signup(self, email: str, password: str, full_name: str = "") -> dict[str, Any]:
        return self._request(
            "POST",
            "/auth/signup",
            {"email": email, "password": password, "full_name": full_name},
        )

    def login(self, email: str, password: str) -> dict[str, Any]:
        return self._request("POST", "/auth/login", {"email": email, "password": password})

    def authorize_session(self, token: str) -> dict[str, Any]:
        response = self._request("GET", "/auth/session", token=token)
        account = response.get("account", response)
        if not isinstance(account, dict):
            raise AuthError("Auth server returned an invalid account payload.")
        return account

    def create_desktop_login_request(self) -> dict[str, Any]:
        return self._request("POST", "/desktop-login/create")

    def consume_desktop_login_request(
        self,
        request_id: str,
        action: str = "ielts_app_launch",
        metadata: dict[str, Any] | None = None,
        consume_use: bool = True,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/desktop-login/consume",
            {
                "request_id": request_id,
                "action": action,
                "metadata": metadata or {},
                "consume_use": consume_use,
            },
        )

    def record_use(
        self,
        token: str,
        action: str = "ielts_app_launch",
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        response = self._request(
            "POST",
            "/usage/consume",
            {"action": action, "metadata": metadata or {}},
            token=token,
        )
        account = response.get("account", response)
        if not isinstance(account, dict):
            raise AuthError("Auth server returned an invalid usage payload.")
        return account



    def get_progress(self, token: str) -> dict[str, Any]:
        response = self._request("GET", "/progress", token=token)
        progress = response.get("progress", response)
        if not isinstance(progress, dict):
            raise AuthError("Auth server returned an invalid progress payload.")
        return progress

    def record_skill_completion(
        self,
        token: str,
        book_number: int,
        test_number: int,
        skill: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        response = self._request(
            "POST",
            "/progress/complete-skill",
            {
                "book_number": book_number,
                "test_number": test_number,
                "skill": skill,
                "metadata": metadata or {},
            },
            token=token,
        )
        progress = response.get("progress", response)
        if not isinstance(progress, dict):
            raise AuthError("Auth server returned an invalid progress payload.")
        return progress

    def logout(self, token: str) -> None:
        self._request("POST", "/auth/logout", token=token)
