from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DEFAULT_SPEAKING_API_URL = (
    "https://moonlit101--ielts-speaking-api-api.modal.run"
)


class SpeakingAPIError(RuntimeError):
    pass


class SpeakingModalClient:
    """Plain HTTPS client for the deployed Modal Speaking backend.

    This client deliberately does not import or use the Modal Python SDK, so a
    student laptop never needs ``modal setup`` or access to the owner's Modal
    account.
    """

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        request_timeout: tuple[float, float] = (30.0, 300.0),
    ) -> None:
        self.base_url = (
            base_url
            or os.getenv("IELTS_SPEAKING_API_URL", "").strip()
            or DEFAULT_SPEAKING_API_URL
        ).rstrip("/")
        self.api_key = (
            api_key
            if api_key is not None
            else os.getenv("IELTS_SPEAKING_API_KEY", "").strip()
        )
        self.request_timeout = request_timeout
        self.session = requests.Session()
        retries = Retry(
            total=4,
            connect=4,
            read=2,
            status=3,
            backoff_factor=1.0,
            status_forcelist=(408, 425, 429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET", "POST"}),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retries, pool_connections=8, pool_maxsize=8)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    @property
    def headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["x-api-key"] = self.api_key
        return headers

    def _json_response(self, response: requests.Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as exc:
            body = response.text[:1500]
            raise SpeakingAPIError(
                f"The Speaking server returned non-JSON data (HTTP {response.status_code}).\n{body}"
            ) from exc
        if not response.ok:
            detail = payload.get("detail") if isinstance(payload, dict) else payload
            raise SpeakingAPIError(f"Speaking server HTTP {response.status_code}: {detail}")
        if not isinstance(payload, dict):
            raise SpeakingAPIError("The Speaking server returned an unexpected response shape.")
        return payload

    def health(self) -> dict[str, Any]:
        response = self.session.get(
            f"{self.base_url}/health",
            headers=self.headers,
            timeout=self.request_timeout,
        )
        return self._json_response(response)

    def start_session(
        self,
        test_number: int,
        expected_answers: list[dict[str, Any]],
        client_version: str = "modal-speaking-v1",
    ) -> dict[str, Any]:
        response = self.session.post(
            f"{self.base_url}/sessions/start",
            headers={**self.headers, "Content-Type": "application/json"},
            json={
                "test_number": int(test_number),
                "expected_answers": expected_answers,
                "client_version": client_version,
            },
            timeout=self.request_timeout,
        )
        return self._json_response(response)

    def upload_answer(
        self,
        session_id: str,
        answer_index: int,
        part: str,
        question: str,
        wav_path: str | Path,
    ) -> dict[str, Any]:
        path = Path(wav_path)
        if not path.is_file():
            raise SpeakingAPIError(f"Recorded answer not found: {path}")
        if path.stat().st_size <= 44:
            raise SpeakingAPIError(f"Recorded answer is empty: {path}")

        with path.open("rb") as audio_handle:
            response = self.session.post(
                f"{self.base_url}/sessions/{quote(session_id, safe='')}/answers",
                headers=self.headers,
                files={
                    "audio": (path.name, audio_handle, "audio/wav"),
                },
                data={
                    "answer_index": str(int(answer_index)),
                    "part": part,
                    "question": question,
                },
                timeout=(max(self.request_timeout[0], 60.0), max(self.request_timeout[1], 1800.0)),
            )
        return self._json_response(response)

    def session_status(self, session_id: str) -> dict[str, Any]:
        response = self.session.get(
            f"{self.base_url}/sessions/{quote(session_id, safe='')}",
            headers=self.headers,
            timeout=self.request_timeout,
        )
        return self._json_response(response)

    def finalize(self, session_id: str) -> dict[str, Any]:
        response = self.session.post(
            f"{self.base_url}/sessions/{quote(session_id, safe='')}/finalize",
            headers={**self.headers, "Content-Type": "application/json"},
            json={},
            timeout=self.request_timeout,
        )
        return self._json_response(response)

    def job_status(self, job_id: str) -> dict[str, Any]:
        response = self.session.get(
            f"{self.base_url}/jobs/{quote(job_id, safe='')}",
            headers=self.headers,
            timeout=self.request_timeout,
        )
        return self._json_response(response)

    def poll_until_done(
        self,
        job_id: str,
        poll_seconds: float = 4.0,
        progress_callback: Callable[[dict[str, Any]], None] | None = None,
        overall_timeout: float | None = None,
    ) -> dict[str, Any]:
        started = time.monotonic()
        last_payload: dict[str, Any] = {}
        while True:
            if overall_timeout is not None and time.monotonic() - started > overall_timeout:
                raise SpeakingAPIError(
                    f"Speaking job {job_id} is still running after {overall_timeout:.0f} seconds."
                )
            try:
                payload = self.job_status(job_id)
                last_payload = payload
                if progress_callback:
                    progress_callback(payload)
                status = str(payload.get("status", "")).lower()
                if status in {"done", "completed", "success"}:
                    result = payload.get("result")
                    if isinstance(result, dict):
                        return result
                    return payload
                if status in {"error", "failed", "cancelled"}:
                    raise SpeakingAPIError(
                        str(payload.get("error") or payload.get("detail") or "Speaking job failed")
                    )
            except (requests.ConnectionError, requests.Timeout):
                # Polling is idempotent: simply ask about the same job again.
                pass
            time.sleep(max(1.0, poll_seconds))

    def _download(self, url: str, destination: str | Path) -> Path:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.session.get(
            url,
            headers=self.headers,
            timeout=(self.request_timeout[0], 600.0),
            stream=True,
        ) as response:
            if not response.ok:
                try:
                    detail = response.json().get("detail")
                except Exception:
                    detail = response.text[:1000]
                raise SpeakingAPIError(f"Download failed (HTTP {response.status_code}): {detail}")
            temporary = path.with_suffix(path.suffix + ".part")
            with temporary.open("wb") as handle:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        handle.write(chunk)
            temporary.replace(path)
        return path

    def download_final_audio(self, job_id: str, destination: str | Path) -> Path:
        return self._download(
            f"{self.base_url}/jobs/{quote(job_id, safe='')}/audio",
            destination,
        )

    def download_bundle(self, job_id: str, destination: str | Path) -> Path:
        return self._download(
            f"{self.base_url}/jobs/{quote(job_id, safe='')}/download",
            destination,
        )

    def save_debug_config(self, destination: str | Path) -> None:
        payload = {
            "base_url": self.base_url,
            "api_key_configured": bool(self.api_key),
        }
        Path(destination).write_text(json.dumps(payload, indent=2), encoding="utf-8")
