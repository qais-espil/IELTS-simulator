from __future__ import annotations

from typing import Any

try:
    from .api_client import AuthApiClient, get_api_url
    from .auth_service import AuthError, get_user_progress, record_skill_completion
except ImportError:  # pragma: no cover - supports running from auth_portal directly
    from api_client import AuthApiClient, get_api_url
    from auth_service import AuthError, get_user_progress, record_skill_completion


class ProgressClient:
    """Read and update Cambridge 16 skill progress for the desktop app.

    When IELTS_AUTH_API_URL is configured, progress is written through the hosted
    API with the session token returned by the desktop-login handoff. During
    local development, the client writes to the shared SQLite auth database.
    """

    def __init__(self, account: dict[str, Any]):
        self.account = dict(account)
        self.api_url = get_api_url()
        self.api_client = AuthApiClient(self.api_url) if self.api_url else None
        self.session_token = str(
            self.account.get("session_token") or self.account.get("token") or ""
        ).strip()
        self.user_id = int(self.account.get("user_id") or 0)

    def _require_token(self) -> str:
        if not self.session_token:
            raise AuthError("Desktop session token was not returned by the auth server.")
        return self.session_token

    def _require_user_id(self) -> int:
        if self.user_id <= 0:
            raise AuthError("Desktop account payload did not include a user id.")
        return self.user_id

    def get_progress(self) -> dict[str, Any]:
        if self.api_client is not None:
            return self.api_client.get_progress(self._require_token())
        return get_user_progress(self._require_user_id())

    def record_skill_completion(
        self,
        *,
        book_number: int,
        test_number: int,
        skill: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if self.api_client is not None:
            return self.api_client.record_skill_completion(
                self._require_token(),
                book_number,
                test_number,
                skill,
                metadata=metadata,
            )
        return record_skill_completion(
            self._require_user_id(),
            book_number,
            test_number,
            skill,
            metadata=metadata,
        )
