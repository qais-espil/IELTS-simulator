import base64
import json
import mimetypes
import os
import time
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests
import sounddevice as sd
import soundfile as sf


AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}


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
    for path in output_dir.rglob("*"):
        if not path.is_file():
            continue
        lower_name = path.name.lower()
        if lower_name == "feedback.txt":
            feedback_txt = str(path)
        elif path.suffix.lower() in AUDIO_SUFFIXES and audio_path is None:
            audio_path = str(path)
    return {"audio_path": audio_path, "feedback_txt": feedback_txt}


def _save_json_outputs(data: dict, output_dir: Path) -> dict:
    audio_path = None
    feedback_txt = None

    feedback_text = data.get("feedback_text") or data.get("feedback") or data.get("text")
    if feedback_text:
        feedback_path = output_dir / "feedback.txt"
        feedback_path.write_text(str(feedback_text), encoding="utf-8")
        feedback_txt = str(feedback_path)

    audio_b64 = data.get("audio_base64") or data.get("audio")
    if audio_b64:
        audio_bytes = base64.b64decode(audio_b64)
        suffix = data.get("audio_extension") or ".wav"
        if not str(suffix).startswith("."):
            suffix = f".{suffix}"
        audio_path_obj = output_dir / f"final_feedback{suffix}"
        audio_path_obj.write_bytes(audio_bytes)
        audio_path = str(audio_path_obj)

    return {"audio_path": audio_path, "feedback_txt": feedback_txt}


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
        or data.get("audio_base64")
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
    if audio_url and not outputs.get("audio_path"):
        outputs["audio_path"] = _download_url(_full_url(base_url, audio_url), headers, output_dir, "final_feedback.wav")
    if feedback_url and not outputs.get("feedback_txt"):
        outputs["feedback_txt"] = _download_url(_full_url(base_url, feedback_url), headers, output_dir, "feedback.txt")

    return outputs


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
