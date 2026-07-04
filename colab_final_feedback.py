import base64
import json
import mimetypes
import os
import threading
import time
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests
import sounddevice as sd
import soundfile as sf


AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
_DOTENV_LOADED = False
_PRONUNCIATION_REQUEST_LOCK = threading.Lock()


def _load_local_env() -> None:
    global _DOTENV_LOADED
    if _DOTENV_LOADED:
        return
    _DOTENV_LOADED = True

    candidates: list[Path] = []
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for parent in (start, *start.parents):
            candidate = parent / ".env"
            if candidate not in candidates:
                candidates.append(candidate)

    for env_path in candidates:
        if not env_path.exists():
            continue
        for raw_line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if not key or key in os.environ:
                continue
            os.environ[key] = value.strip().strip("\"'")
        return


_load_local_env()


def _headers(api_key: str) -> dict[str, str]:
    headers = {"ngrok-skip-browser-warning": "true"}
    if api_key:
        headers["x-api-key"] = api_key
    return headers


def _api_url() -> str:
    return (
        os.getenv("COLAB_FINAL_FEEDBACK_API_URL")
        or os.getenv("PRONUNCIATION_API_URL")
        or os.getenv("pronunciation_api_url")
        or ""
    ).strip().rstrip("/")


def _api_key() -> str:
    return (
        os.getenv("COLAB_FINAL_FEEDBACK_API_KEY")
        or os.getenv("PRONUNCIATION_API_KEY")
        or os.getenv("pronunciation_api_key")
        or ""
    ).strip()


def _full_url(base_url: str, path_or_url: str) -> str:
    if path_or_url.startswith(("http://", "https://")):
        return path_or_url
    return urljoin(base_url + "/", path_or_url.lstrip("/"))


def _save_audio_bytes(content: bytes, content_type: str, output_dir: Path, stem: str) -> str:
    guessed = mimetypes.guess_extension(content_type.split(";")[0].strip()) if content_type else None
    suffix = guessed if guessed in AUDIO_SUFFIXES else ".wav"
    path = output_dir / f"{stem}{suffix}"
    path.write_bytes(content)
    return str(path)


def _extract_final_outputs(zip_path: Path, output_dir: Path) -> dict:
    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(output_dir)

    audio_path = None
    feedback_txt = None
    report_path = None
    for path in output_dir.rglob("*"):
        if not path.is_file():
            continue
        lower_name = path.name.lower()
        if lower_name == "feedback.txt":
            feedback_txt = str(path)
        elif (
            report_path is None
            and path.suffix.lower() in {".txt", ".md", ".json", ".html", ".pdf"}
            and any(token in lower_name for token in ("report", "summary", "final"))
            and lower_name != "feedback.txt"
        ):
            report_path = str(path)
        elif path.suffix.lower() in AUDIO_SUFFIXES and audio_path is None:
            audio_path = str(path)
    return {"audio_path": audio_path, "feedback_txt": feedback_txt, "report_path": report_path}


def _save_json_outputs(data: dict, output_dir: Path) -> dict:
    audio_path = None
    feedback_txt = None
    report_path = None

    feedback_text = data.get("feedback_text") or data.get("feedback") or data.get("text")
    if feedback_text:
        feedback_path = output_dir / "feedback.txt"
        feedback_path.write_text(str(feedback_text), encoding="utf-8")
        feedback_txt = str(feedback_path)

    report_text = data.get("report_text") or data.get("final_report") or data.get("summary_report") or data.get("report")
    if report_text:
        report_path_obj = output_dir / "final_report.txt"
        report_path_obj.write_text(str(report_text), encoding="utf-8")
        report_path = str(report_path_obj)

    audio_b64 = data.get("audio_base64") or data.get("audio")
    if audio_b64:
        audio_bytes = base64.b64decode(audio_b64)
        suffix = data.get("audio_extension") or ".wav"
        if not str(suffix).startswith("."):
            suffix = f".{suffix}"
        audio_path_obj = output_dir / f"final_feedback{suffix}"
        audio_path_obj.write_bytes(audio_bytes)
        audio_path = str(audio_path_obj)

    return {"audio_path": audio_path, "feedback_txt": feedback_txt, "report_path": report_path}


def _download_url(url: str, headers: dict, output_dir: Path, fallback_name: str) -> str | None:
    if not url:
        return None
    response = requests.get(url, headers=headers, timeout=120)
    response.raise_for_status()
    content_type = response.headers.get("content-type", "")
    if "text" in content_type or fallback_name.endswith(".txt"):
        path = output_dir / fallback_name
        path.write_text(response.text, encoding="utf-8", errors="replace")
        return str(path)
    return _save_audio_bytes(response.content, content_type, output_dir, Path(fallback_name).stem)


def _transcript_from_json(data: dict) -> str:
    for key in ("transcript", "transcription", "transcript_text"):
        value = data.get(key)
        if value:
            return str(value).strip()
    return ""


def _transcript_from_output_dir(output_dir: Path) -> str:
    preferred_names = {
        "transcript.txt",
        "transcription.txt",
    }
    for path in output_dir.rglob("*"):
        if path.is_file() and path.name.lower() in preferred_names:
            return path.read_text(encoding="utf-8", errors="replace").strip()

    for path in output_dir.rglob("*.json"):
        try:
            transcript = _transcript_from_json(json.loads(path.read_text(encoding="utf-8", errors="replace")))
        except Exception:
            transcript = ""
        if transcript:
            return transcript
    return ""


def _play_audio(audio_path: str) -> None:
    audio, sample_rate = sf.read(audio_path, dtype="float32")
    sd.play(audio, sample_rate)
    sd.wait()


def _is_ready_payload(data: dict) -> bool:
    status = str(data.get("status") or data.get("state") or "").lower()
    return bool(
        data.get("ready")
        or data.get("done")
        or data.get("completed")
        or status in {"ready", "done", "complete", "completed", "success", "finished"}
        or data.get("audio_url")
        or data.get("audio_path")
        or data.get("audio_base64")
        or data.get("feedback_url")
        or data.get("feedback_txt_url")
        or data.get("report_url")
        or data.get("final_report_url")
        or data.get("summary_report_url")
    )


def _handle_result_response(response: requests.Response, base_url: str, headers: dict, output_dir: Path) -> dict:
    content_type = response.headers.get("content-type", "").lower()

    if "application/zip" in content_type or response.content[:2] == b"PK":
        zip_path = output_dir / "colab_final_feedback.zip"
        zip_path.write_bytes(response.content)
        outputs = _extract_final_outputs(zip_path, output_dir)
        outputs["zip_path"] = str(zip_path)
        return outputs

    if content_type.startswith("audio/"):
        return {
            "audio_path": _save_audio_bytes(response.content, content_type, output_dir, "final_feedback"),
            "feedback_txt": None,
        }

    if not response.content.strip():
        return {"audio_path": None, "feedback_txt": None}

    data = response.json()
    outputs = _save_json_outputs(data, output_dir)

    audio_url = data.get("audio_url") or data.get("audio_path")
    feedback_url = data.get("feedback_url") or data.get("feedback_txt_url")
    report_url = (
        data.get("report_url")
        or data.get("final_report_url")
        or data.get("summary_report_url")
        or data.get("report_path")
    )
    if audio_url and not outputs.get("audio_path"):
        outputs["audio_path"] = _download_url(_full_url(base_url, audio_url), headers, output_dir, "final_feedback.wav")
    if feedback_url and not outputs.get("feedback_txt"):
        outputs["feedback_txt"] = _download_url(_full_url(base_url, feedback_url), headers, output_dir, "feedback.txt")
    if report_url and not outputs.get("report_path"):
        outputs["report_path"] = _download_url(_full_url(base_url, report_url), headers, output_dir, "final_report.txt")

    return outputs


def request_colab_pronunciation_report(
    *,
    test_number: int,
    answer_entry: dict,
    answers_folder: str,
) -> dict:
    """
    Send one recorded answer to the Colab /analyze endpoint immediately.

    The Colab notebook transcribes the audio, runs pronunciation analysis, and
    returns a zip with pronunciation reports plus transcript.txt.
    """
    base_url = _api_url()
    api_key = _api_key()
    answer_index = answer_entry.get("index")
    output_dir = Path(answers_folder) / "colab_pronunciation" / f"test_{test_number}" / f"answer_{answer_index}"
    output_dir.mkdir(parents=True, exist_ok=True)

    result = {
        "ok": False,
        "api_url": base_url,
        "test_number": test_number,
        "answer_index": answer_index,
        "zip_path": None,
        "extract_dir": str(output_dir),
        "files": [],
        "transcript": "",
        "response_seconds": None,
        "error": None,
    }

    if not base_url:
        result["error"] = "PRONUNCIATION_API_URL is empty."
        return result

    audio_path = answer_entry.get("wav_path")
    if not audio_path or not os.path.exists(audio_path):
        result["error"] = "Recorded answer audio file was not found."
        return result

    analyze_path = os.getenv("PRONUNCIATION_ANALYZE_PATH", "/analyze")
    analyze_url = _full_url(base_url, analyze_path)
    timeout_seconds = int(os.getenv("PRONUNCIATION_ANALYZE_TIMEOUT_SEC", "1800"))
    headers = _headers(api_key)
    mime_type = mimetypes.guess_type(audio_path)[0] or "audio/wav"
    start = time.time()

    try:
        with _PRONUNCIATION_REQUEST_LOCK:
            with open(audio_path, "rb") as handle:
                response = requests.post(
                    analyze_url,
                    headers=headers,
                    files={"audio": (os.path.basename(audio_path), handle, mime_type)},
                    timeout=timeout_seconds,
                )
        result["response_seconds"] = round(time.time() - start, 2)
        if response.status_code >= 400:
            try:
                error_detail = response.json()
            except ValueError:
                error_detail = response.text
            raise RuntimeError(f"HTTP {response.status_code} from Colab /analyze: {error_detail}")
        response.raise_for_status()

        content_type = response.headers.get("content-type", "").lower()
        if "application/zip" in content_type or response.content[:2] == b"PK":
            zip_path = output_dir / "hmamba_reports.zip"
            zip_path.write_bytes(response.content)
            with zipfile.ZipFile(zip_path, "r") as archive:
                archive.extractall(output_dir)
            result["zip_path"] = str(zip_path)
            result["files"] = [str(path) for path in sorted(output_dir.rglob("*")) if path.is_file()]
            result["transcript"] = _transcript_from_output_dir(output_dir)
        elif "application/json" in content_type:
            payload = response.json()
            json_path = output_dir / "hmamba_report_response.json"
            json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            result["files"] = [str(json_path)]
            result["transcript"] = _transcript_from_json(payload)
        else:
            raw_path = output_dir / "hmamba_report_response.bin"
            raw_path.write_bytes(response.content)
            result["files"] = [str(raw_path)]

        if not result["transcript"]:
            raise RuntimeError("Colab response did not include transcript.txt or a transcript field.")

        result["ok"] = True
        print(f"[COLAB PRON] Answer {answer_index} report downloaded -> {output_dir}")
        return result
    except Exception as exc:
        result["response_seconds"] = result["response_seconds"] or round(time.time() - start, 2)
        result["error"] = str(exc)
        print(f"[COLAB PRON][ERROR] Answer {answer_index}: {exc}")
        return result


def _poll_for_final_outputs(
    base_url: str,
    headers: dict,
    output_dir: Path,
    submit_payload: dict,
    timeout_seconds: int,
    poll_seconds: int,
) -> dict:
    poll_url = (
        submit_payload.get("poll_url")
        or submit_payload.get("status_url")
        or submit_payload.get("result_url")
    )
    job_id = submit_payload.get("job_id") or submit_payload.get("id")
    if not poll_url:
        poll_template = os.getenv("COLAB_FINAL_FEEDBACK_POLL_PATH", "/final-feedback/{job_id}")
        poll_url = poll_template.format(job_id=job_id) if job_id else "/final-feedback/latest"
    poll_url = _full_url(base_url, poll_url)

    start = time.time()
    last_error = None
    while time.time() - start < timeout_seconds:
        try:
            response = requests.get(poll_url, headers=headers, timeout=60)
            if response.status_code == 404:
                last_error = "final feedback is not ready yet"
            else:
                response.raise_for_status()
                content_type = response.headers.get("content-type", "").lower()
                if "application/json" not in content_type:
                    return _handle_result_response(response, base_url, headers, output_dir)

                data = response.json()
                if _is_ready_payload(data):
                    result_url = data.get("result_url")
                    if result_url and not (data.get("audio_url") or data.get("audio_base64")):
                        result_response = requests.get(
                            _full_url(base_url, result_url),
                            headers=headers,
                            timeout=120,
                        )
                        result_response.raise_for_status()
                        return _handle_result_response(result_response, base_url, headers, output_dir)
                    return _handle_result_response(response, base_url, headers, output_dir)

                last_error = data.get("message") or data.get("status") or "final feedback is still processing"
        except Exception as exc:
            last_error = str(exc)

        print(f"[COLAB FINAL] Waiting for final feedback audio... {last_error}")
        time.sleep(poll_seconds)

    raise TimeoutError(f"Final feedback audio was not ready after {timeout_seconds}s. Last error: {last_error}")


def request_colab_final_feedback_and_play(
    *,
    test_number: int,
    answers_log: list[dict],
    answers_folder: str,
    local_feedback_txt: str | None = None,
) -> dict:
    """
    Send the active speaking test number and all recorded answer audio files to Colab.

    Colab may return the final audio/feedback immediately, or return a job id/status
    URL. In the job case this function keeps checking until the final audio arrives,
    saves it under ``answers/colab_final_feedback``, and plays it.
    """
    base_url = _api_url()
    api_key = _api_key()
    output_dir = Path(answers_folder) / "colab_final_feedback"
    output_dir.mkdir(parents=True, exist_ok=True)

    result = {
        "ok": False,
        "api_url": base_url,
        "test_number": test_number,
        "audio_path": None,
        "feedback_txt": None,
        "report_path": None,
        "error": None,
    }

    if not base_url:
        result["error"] = "COLAB_FINAL_FEEDBACK_API_URL/PRONUNCIATION_API_URL is empty."
        return result

    audio_entries = [
        entry for entry in sorted(answers_log, key=lambda item: item.get("index", 0))
        if entry.get("wav_path") and os.path.exists(entry["wav_path"])
    ]
    if not audio_entries:
        result["error"] = "No recorded answer audio files were found to send to Colab."
        return result

    headers = _headers(api_key)
    submit_path = os.getenv("COLAB_FINAL_FEEDBACK_SUBMIT_PATH", "/final-feedback")
    submit_url = _full_url(base_url, submit_path)
    timeout_seconds = int(os.getenv("COLAB_FINAL_FEEDBACK_TIMEOUT_SEC", "1800"))
    poll_seconds = int(os.getenv("COLAB_FINAL_FEEDBACK_POLL_SEC", "5"))

    metadata = [
        {
            "index": entry.get("index"),
            "part": entry.get("part"),
            "question": entry.get("question"),
            "transcript": entry.get("transcript", ""),
            "proofread_text": entry.get("proofread_text", ""),
        }
        for entry in audio_entries
    ]

    opened_files = []
    try:
        files = []
        for entry in audio_entries:
            path = entry["wav_path"]
            handle = open(path, "rb")
            opened_files.append(handle)
            mime_type = mimetypes.guess_type(path)[0] or "audio/wav"
            files.append(("audios", (os.path.basename(path), handle, mime_type)))

        if local_feedback_txt and os.path.exists(local_feedback_txt):
            handle = open(local_feedback_txt, "rb")
            opened_files.append(handle)
            files.append(("feedback_txt", ("feedback.txt", handle, "text/plain")))

        data = {
            "test_number": str(test_number),
            "metadata_json": json.dumps(metadata, ensure_ascii=False),
        }

        print(f"[COLAB FINAL] Sending test {test_number} with {len(audio_entries)} answer audio files...")
        response = requests.post(
            submit_url,
            headers=headers,
            files=files,
            data=data,
            timeout=timeout_seconds,
        )
        response.raise_for_status()

        content_type = response.headers.get("content-type", "").lower()
        if response.status_code == 202 or "application/json" in content_type:
            payload = response.json() if response.content.strip() else {}
            outputs = (
                _handle_result_response(response, base_url, headers, output_dir)
                if _is_ready_payload(payload)
                else _poll_for_final_outputs(base_url, headers, output_dir, payload, timeout_seconds, poll_seconds)
            )
        else:
            outputs = _handle_result_response(response, base_url, headers, output_dir)

        result.update(outputs)
        if not result.get("audio_path"):
            raise RuntimeError("Colab response did not include a final feedback audio file.")

        print(f"[COLAB FINAL] Final feedback audio received -> {result['audio_path']}")
        _play_audio(result["audio_path"])
        result["ok"] = True
        return result
    except Exception as exc:
        result["error"] = str(exc)
        print(f"[COLAB FINAL][ERROR] {exc}")
        return result
    finally:
        for handle in opened_files:
            try:
                handle.close()
            except OSError:
                pass
