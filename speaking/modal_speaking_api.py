"""Modal backend for the Cambridge IELTS Speaking simulator.

Lifecycle
---------
1. Tkinter uploads each completed WAV to a CPU web endpoint.  It is stored only.
2. Tkinter calls ``/finalize`` after the final expected answer is uploaded.
3. One background job transcribes all answers, then one L4 container processes
   every answer with the pronunciation pipeline in a single batch.
4. The L4 returns and is free to scale down.  CPU work then performs Ollama
   cleanup/feedback, whole-test band matching, report generation, and KittenTTS.

Deploy with:
    python -m modal deploy modal_speaking_api.py
"""

import json
import os
import shutil
import traceback
import uuid
from pathlib import Path
from typing import Any

import modal

APP_NAME = "ielts-speaking-api"
VOLUME_NAME = "ielts-speaking-sessions"
STATUS_DICT_NAME = "ielts-speaking-status"
SECRET_NAME = "custom-secret"
DATA_MOUNT = "/data"
BACKEND_REMOTE = "/root/speaking_backend"
LOCAL_DIR = Path(__file__).resolve().parent
MAX_AUDIO_BYTES = 80 * 1024 * 1024

app = modal.App(APP_NAME)
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
status_store = modal.Dict.from_name(STATUS_DICT_NAME, create_if_missing=True)
service_secret = modal.Secret.from_name(SECRET_NAME)


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
api_image = (
    modal.Image.debian_slim(python_version="3.10")
    .apt_install("ffmpeg", "espeak-ng", "libsndfile1")
    .pip_install(
        "fastapi[standard]>=0.115,<1",
        "python-multipart>=0.0.9",
        "requests>=2.32,<3",
        "pandas>=2.0,<3",
        "numpy>=1.24,<3",
        "soundfile>=0.12,<1",
        "https://github.com/KittenML/KittenTTS/releases/download/0.8.1/kittentts-0.8.1-py3-none-any.whl",
    )
    .run_commands(
        # Cache the small TTS model in the image instead of downloading it per job.
        "python - <<'PY'\n"
        "from kittentts import KittenTTS\n"
        "model = KittenTTS('KittenML/kitten-tts-mini-0.8')\n"
        "print('KittenTTS voices:', model.available_voices)\n"
        "PY"
    )
    .add_local_file(str(LOCAL_DIR / "speaking_prompts.py"), f"{BACKEND_REMOTE}/speaking_prompts.py", copy=True)
    .add_local_file(str(LOCAL_DIR / "speaking_backend_utils.py"), f"{BACKEND_REMOTE}/speaking_backend_utils.py", copy=True)
    .add_local_file(str(LOCAL_DIR / "speech_feedback_analyzer.py"), f"{BACKEND_REMOTE}/speech_feedback_analyzer.py", copy=True)
    .env({"PYTHONPATH": BACKEND_REMOTE})
)

# Keep these first two commands aligned with the user's successful image test,
# allowing Modal's layer cache to reuse the HMamba source/data download.
gpu_image = (
    modal.Image.debian_slim(python_version="3.10")
    .apt_install(
        "git",
        "wget",
        "unzip",
        "ffmpeg",
        "espeak-ng",
        "libsndfile1",
        "build-essential",
    )
    .run_commands(
        "cd /opt && if [ ! -d hmamba/.git ]; then git clone https://github.com/Fuann/hmamba.git; fi",
        "cd /opt/hmamba && if [ ! -d data ]; then wget -O data.zip 'https://www.dropbox.com/scl/fi/2avige1colrltska5746i/data.zip?rlkey=hr5ahgyiihvshnx4f6fm5z7i6&st=iemoz1ot&dl=1' && unzip -oq data.zip && rm -f data.zip; fi",
        "python -m pip install --upgrade pip 'setuptools<70' wheel",
        "python -m pip install torch==2.1.0 torchvision==0.16.0 torchaudio==2.1.0 --index-url https://download.pytorch.org/whl/cu118",
        "python -m pip install numpy==1.23.5 einops==0.7.0 pandas==2.0.3 transformers==4.33.0 phonemizer==3.2.1 soundfile==0.12.1 scipy==1.10.1",
        "python -m pip install --no-deps https://github.com/Dao-AILab/causal-conv1d/releases/download/v1.1.1/causal_conv1d-1.1.1+cu118torch2.1cxx11abiFALSE-cp310-cp310-linux_x86_64.whl https://github.com/state-spaces/mamba/releases/download/v1.2.0.post1/mamba_ssm-1.2.0.post1+cu118torch2.1cxx11abiFALSE-cp310-cp310-linux_x86_64.whl",
        # Install the repository's remaining requirements where compatible, but
        # do not reinstall the CUDA wheels above.
        "cd /opt/hmamba && grep -vE '^(causal-conv1d|mamba-ssm)==' requirements.txt > /tmp/hmamba_requirements.txt && python -m pip install -r /tmp/hmamba_requirements.txt --no-build-isolation",
        # Cache the two models used by the refactored HMamba report runner.
        "python - <<'PY'\n"
        "from torchaudio.pipelines import MMS_FA\n"
        "from transformers import AutoProcessor, AutoModelForCTC\n"
        "MMS_FA.get_model(with_star=False)\n"
        "AutoProcessor.from_pretrained('facebook/wav2vec2-base-960h')\n"
        "AutoModelForCTC.from_pretrained('facebook/wav2vec2-base-960h')\n"
        "print('Pronunciation models cached')\n"
        "PY",
    )
    .add_local_file(str(LOCAL_DIR / "hmamba_core.py"), f"{BACKEND_REMOTE}/hmamba_core.py", copy=True)
    .add_local_file(str(LOCAL_DIR / "speech_feedback_analyzer.py"), f"{BACKEND_REMOTE}/speech_feedback_analyzer.py", copy=True)
    .env({"PYTHONPATH": BACKEND_REMOTE})
)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------
def session_dir(session_id: str) -> Path:
    return Path(DATA_MOUNT) / "sessions" / session_id


def job_dir(job_id: str) -> Path:
    return Path(DATA_MOUNT) / "jobs" / job_id


def load_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def update_job(job_id: str, **changes: Any) -> dict[str, Any]:
    current = status_store.get(job_id, {}) or {}
    current.update(changes)
    status_store[job_id] = current
    return current


def expected_index_map(manifest: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {
        int(item["answer_index"]): item
        for item in manifest.get("expected_answers") or []
    }


def answer_audio_path(session_id: str, answer_index: int) -> Path:
    return session_dir(session_id) / "answers" / f"{answer_index:03d}" / "audio.wav"


def answer_meta_path(session_id: str, answer_index: int) -> Path:
    return session_dir(session_id) / "answers" / f"{answer_index:03d}" / "meta.json"


def uploaded_indexes(session_id: str) -> list[int]:
    answer_root = session_dir(session_id) / "answers"
    if not answer_root.exists():
        return []
    values: list[int] = []
    for child in answer_root.iterdir():
        if child.is_dir() and child.name.isdigit() and (child / "audio.wav").exists():
            values.append(int(child.name))
    return sorted(values)


# ---------------------------------------------------------------------------
# One L4 processes every answer in the finalized speaking test.
# ---------------------------------------------------------------------------
@app.cls(
    image=gpu_image,
    gpu="L4",
    cpu=4,
    memory=16384,
    timeout=3600,
    startup_timeout=1800,
    max_containers=1,
    min_containers=0,
    buffer_containers=0,
    scaledown_window=2,
    volumes={DATA_MOUNT: volume},
)
class HMambaBatch:
    @modal.enter()
    def load_models(self) -> None:
        import sys

        if BACKEND_REMOTE not in sys.path:
            sys.path.insert(0, BACKEND_REMOTE)
        from hmamba_core import PronunciationAnalyzer

        self.analyzer = PronunciationAnalyzer()

    @modal.method()
    def analyze_all(self, job_id: str, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        import torch

        volume.reload()
        output: list[dict[str, Any]] = []
        for ordinal, item in enumerate(items, start=1):
            index = int(item["answer_index"])
            answer_root = job_dir(job_id) / "answers" / f"{index:03d}"
            raw_dir = answer_root / "hmamba_raw"
            raw_dir.mkdir(parents=True, exist_ok=True)

            # Pronunciation analysis is useful evidence, but one malformed/empty
            # alignment must never abort the student's entire Speaking report.
            try:
                report = self.analyzer.analyze(
                    item["audio_path"], item.get("transcript", ""), str(raw_dir)
                )
                output.append(
                    {
                        "answer_index": index,
                        "raw_dir": str(raw_dir),
                        "ok": True,
                        "summary": report.get("summary") or {},
                        "error": "",
                    }
                )
                status_message = f"Pronunciation analysis {ordinal}/{len(items)}"
            except Exception as exc:
                error_text = f"{type(exc).__name__}: {exc}"
                trace = traceback.format_exc()
                error_payload = {
                    "answer_index": index,
                    "stage": "hmamba_pronunciation",
                    "error": error_text,
                    "traceback": trace[-12000:],
                    "note": (
                        "Pronunciation analysis failed for this answer only. "
                        "The rest of the Speaking evaluation continued."
                    ),
                }
                write_json(answer_root / "pronunciation_error.json", error_payload)
                output.append(
                    {
                        "answer_index": index,
                        "raw_dir": str(raw_dir),
                        "ok": False,
                        "summary": {},
                        "error": error_text,
                    }
                )
                status_message = (
                    f"Pronunciation analysis {ordinal}/{len(items)} skipped after an error; "
                    "continuing with remaining answers"
                )

            update_job(
                job_id,
                status="hmamba",
                progress=35 + int((ordinal / max(1, len(items))) * 30),
                message=status_message,
            )
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        volume.commit()
        return output


# ---------------------------------------------------------------------------
# Full finalized session processor (CPU except for HMambaBatch above).
# ---------------------------------------------------------------------------
@app.function(
    image=api_image,
    cpu=8,
    memory=16384,
    timeout=7200,
    secrets=[service_secret],
    volumes={DATA_MOUNT: volume},
    max_containers=4,
)
def process_session(job_id: str, session_id: str) -> dict[str, Any]:
    import sys

    if BACKEND_REMOTE not in sys.path:
        sys.path.insert(0, BACKEND_REMOTE)

    from speaking_backend_utils import (
        calculate_overall_band,
        clean_hmamba_reports,
        count_fillers_from_transcript,
        fallback_answer_feedback,
        fallback_band_result,
        generate_answer_feedback,
        generate_band_result,
        generate_original_overall_summary,
        generate_spoken_summary,
        generate_tts_wav,
        json_safe,
        make_backend_tables,
        make_long_overall_report,
        read_json,
        transcribe_with_elevenlabs,
        utc_now_iso,
        write_json as utility_write_json,
        zip_directory,
    )
    from speech_feedback_analyzer import analyze_reports, make_feedback

    try:
        update_job(
            job_id,
            status="starting",
            progress=2,
            message="Loading the completed speaking session",
            error="",
        )
        volume.reload()
        manifest = load_json(session_dir(session_id) / "session.json")
        if not manifest:
            raise FileNotFoundError(f"Session manifest not found: {session_id}")
        expected = sorted(
            manifest.get("expected_answers") or [],
            key=lambda item: int(item["answer_index"]),
        )
        missing = [
            int(item["answer_index"])
            for item in expected
            if not answer_audio_path(session_id, int(item["answer_index"])).exists()
        ]
        if missing:
            raise RuntimeError(f"Cannot process session; missing answer indexes: {missing}")

        output_root = job_dir(job_id)
        answers_root = output_root / "answers"
        output_root.mkdir(parents=True, exist_ok=True)
        answers_root.mkdir(parents=True, exist_ok=True)
        shutil.copy2(session_dir(session_id) / "session.json", output_root / "session.json")

        # 1) Transcribe all answers before any L4 starts.
        transcript_items: list[dict[str, Any]] = []
        for ordinal, expected_item in enumerate(expected, start=1):
            index = int(expected_item["answer_index"])
            audio_path = answer_audio_path(session_id, index)
            answer_out = answers_root / f"{index:03d}"
            answer_out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(audio_path, answer_out / f"answer_{index}.wav")
            update_job(
                job_id,
                status="transcribing",
                progress=5 + int((ordinal - 1) / max(1, len(expected)) * 25),
                message=f"Transcribing answer {ordinal}/{len(expected)}",
            )
            transcription = transcribe_with_elevenlabs(audio_path)
            transcript = str(transcription.get("text") or "").strip()
            utility_write_json(answer_out / "elevenlabs_transcription.json", transcription)
            (answer_out / "transcript.txt").write_text(transcript + "\n", encoding="utf-8")
            transcript_items.append(
                {
                    "answer_index": index,
                    "part": expected_item.get("part", "Part 1"),
                    "question": expected_item.get("question", ""),
                    "audio_path": str(audio_path),
                    "server_audio_path": str(answer_out / f"answer_{index}.wav"),
                    "transcript": transcript,
                    "transcription": {
                        "language_code": transcription.get("language_code"),
                        "language_probability": transcription.get("language_probability"),
                        "seconds": transcription.get("seconds"),
                    },
                    "filler_info": count_fillers_from_transcript(transcript),
                }
            )
        utility_write_json(output_root / "all_transcripts.json", transcript_items)
        volume.commit()

        # 2) Exactly one L4 batch for all answer recordings.
        update_job(
            job_id,
            status="hmamba_starting",
            progress=31,
            message="Starting one L4 for all pronunciation analyses",
        )
        hmamba_results = HMambaBatch().analyze_all.remote(job_id, transcript_items)
        hmamba_by_index = {
            int(item.get("answer_index")): item for item in (hmamba_results or [])
        }

        # The GPU method has returned. The L4 has no more work and may scale down.
        update_job(
            job_id,
            status="cleaning",
            progress=67,
            message="Cleaning ASR/alignment artefacts and generating feedback",
        )
        volume.reload()

        # 3) Clean reports, then preserve the user's part-specific prompts.
        part_context: dict[str, str] = {"Part 1": "", "Part 2": "", "Part 3": ""}
        for item in transcript_items:
            block = f"Question: {item['question']}\nCandidate answer: {item['transcript']}"
            part = str(item["part"])
            part_context[part] = (part_context.get(part, "") + "\n\n" + block).strip()

        answer_results: list[dict[str, Any]] = []
        for ordinal, item in enumerate(transcript_items, start=1):
            index = int(item["answer_index"])
            answer_out = answers_root / f"{index:03d}"
            raw_dir = answer_out / "hmamba_raw"
            clean_dir = answer_out / "hmamba_clean"
            hmamba_item = hmamba_by_index.get(index) or {}
            pronunciation_error = str(hmamba_item.get("error") or "").strip()

            if not pronunciation_error:
                try:
                    cleanup = clean_hmamba_reports(raw_dir, clean_dir)
                    metrics = json_safe(analyze_reports(clean_dir))
                    speech_report = make_feedback(clean_dir)
                except Exception as pronunciation_exc:
                    pronunciation_error = (
                        f"{type(pronunciation_exc).__name__}: {pronunciation_exc}"
                    )
                    cleanup = {
                        "skipped": True,
                        "reason": "pronunciation post-processing failed",
                    }
                    metrics = {
                        "available": False,
                        "processing_error": pronunciation_error,
                    }
                    speech_report = (
                        "Pronunciation analysis could not be completed for this answer "
                        "because the pronunciation pipeline encountered a processing error. "
                        "This answer was excluded from pronunciation evidence, while the "
                        "rest of the Speaking evaluation continued."
                    )
                    utility_write_json(
                        answer_out / "pronunciation_error.json",
                        {
                            "answer_index": index,
                            "stage": "pronunciation_postprocessing",
                            "error": pronunciation_error,
                            "note": speech_report,
                        },
                    )
            else:
                cleanup = {
                    "skipped": True,
                    "reason": "HMamba pronunciation analysis failed",
                }
                metrics = {
                    "available": False,
                    "processing_error": pronunciation_error,
                }
                speech_report = (
                    "Pronunciation analysis could not be completed for this answer "
                    "because the pronunciation pipeline encountered a processing error. "
                    "This answer was excluded from pronunciation evidence, while the "
                    "rest of the Speaking evaluation continued."
                )

            metrics["filler_info"] = item["filler_info"]
            # Analyzer counts fillers from the word rows. Add the transcript count
            # as an auditable value because ElevenLabs may emit filler events that
            # are not retained as lexical words by forced alignment.
            metrics.setdefault("flow", {})["transcript_filler_count"] = item[
                "filler_info"
            ]["total"]
            (answer_out / "clean_speech_feedback.md").write_text(
                speech_report, encoding="utf-8"
            )
            pronunciation_evidence = {
                "available": not bool(pronunciation_error),
                "processing_error": pronunciation_error,
                "metrics": metrics,
                "artifact_cleanup": cleanup,
                "clean_speech_report": speech_report,
            }
            try:
                feedback = generate_answer_feedback(
                    part=str(item["part"]),
                    question=str(item["question"]),
                    transcript=str(item["transcript"]),
                    cumulative_part_transcript=part_context.get(str(item["part"]), ""),
                    pronunciation_evidence=pronunciation_evidence,
                )
            except Exception as feedback_exc:
                feedback = fallback_answer_feedback(
                    str(item["part"]), str(item["transcript"]), metrics
                )
                feedback["generation_error"] = repr(feedback_exc)

            if pronunciation_error and isinstance(feedback, dict):
                feedback["pronunciation_processing_warning"] = (
                    "Pronunciation analysis was unavailable for this answer because "
                    f"the pronunciation pipeline returned an error: {pronunciation_error}. "
                    "This answer was not used as pronunciation evidence."
                )

            answer_result = json_safe({
                **item,
                "feedback": feedback,
                "pronunciation_metrics": metrics,
                "pronunciation_available": not bool(pronunciation_error),
                "pronunciation_processing_error": pronunciation_error,
                "artifact_cleanup": cleanup,
                "server_answer_dir": str(answer_out),
            })
            answer_results.append(answer_result)
            utility_write_json(answer_out / "answer_result.json", answer_result)
            update_job(
                job_id,
                status="feedback",
                progress=68 + int(ordinal / max(1, len(transcript_items)) * 19),
                message=f"Generating answer feedback {ordinal}/{len(transcript_items)}",
            )

        # 4) Whole-test original summary + four-criterion internal band matcher.
        try:
            original_summary = generate_original_overall_summary(answer_results)
        except Exception as exc:
            original_summary = (
                "The original three-skill summary could not be generated. "
                f"The detailed per-answer feedback remains available. Error: {exc!r}"
            )
        try:
            band_result = generate_band_result(answer_results)
        except Exception as exc:
            band_result = fallback_band_result(answer_results)
            band_result["generation_error"] = repr(exc)
        overall_band = calculate_overall_band(band_result)
        pronunciation_warnings = [
            {
                "answer_index": int(item["answer_index"]),
                "part": item.get("part"),
                "question": item.get("question"),
                "error": item.get("pronunciation_processing_error"),
            }
            for item in answer_results
            if item.get("pronunciation_processing_error")
        ]
        long_report = make_long_overall_report(
            band_result, overall_band, original_summary
        )
        if pronunciation_warnings:
            warning_lines = [
                "",
                "PRONUNCIATION PROCESSING NOTE",
                (
                    f"Pronunciation processing could not be completed for "
                    f"{len(pronunciation_warnings)} of {len(answer_results)} answers. "
                    "Those answers were excluded from HMamba pronunciation evidence; "
                    "the remaining Speaking evaluation continued normally."
                ),
            ]
            for warning in pronunciation_warnings:
                warning_lines.append(
                    f"- Answer {warning['answer_index']}: {warning['error']}"
                )
            long_report = long_report.rstrip() + "\n" + "\n".join(warning_lines) + "\n"

        result_payload: dict[str, Any] = {
            "ok": True,
            "job_id": job_id,
            "session_id": session_id,
            "test_number": manifest.get("test_number"),
            "created_at": manifest.get("created_at"),
            "completed_at": utc_now_iso(),
            "answer_count": len(answer_results),
            "answers": answer_results,
            "bands": {
                key: band_result[key]
                for key in (
                    "fluency_coherence",
                    "lexical_resource",
                    "grammar",
                    "pronunciation",
                )
            },
            "overall_band": overall_band,
            "strengths": band_result.get("strengths") or [],
            "weaknesses": band_result.get("weaknesses") or [],
            "actionable_suggestions": band_result.get("actionable_suggestions")
            or [],
            "original_partwise_summary": original_summary,
            "overall_long_report": long_report,
            "pronunciation_processing_warnings": pronunciation_warnings,
            "pronunciation_evidence_answers": (
                len(answer_results) - len(pronunciation_warnings)
            ),
        }
        result_payload = json_safe(result_payload)
        spoken_summary = generate_spoken_summary(result_payload)
        result_payload["overall_short_summary"] = spoken_summary
        final_audio = generate_tts_wav(
            spoken_summary, output_root / "final_feedback.wav", voice="Jasper"
        )
        result_payload["final_audio_filename"] = final_audio.name

        (output_root / "overall_report.txt").write_text(
            long_report, encoding="utf-8"
        )
        (output_root / "spoken_summary.txt").write_text(
            spoken_summary + "\n", encoding="utf-8"
        )
        make_backend_tables(answer_results, output_root)

        # Bundle everything except the bundle itself.  Put the final filename in
        # result.json before zipping so the downloaded archive is self-contained.
        bundle = output_root / "ielts_speaking_complete_report.zip"
        result_payload["bundle_filename"] = bundle.name
        utility_write_json(output_root / "result.json", result_payload)
        zip_directory(output_root, bundle)
        volume.commit()

        update_job(
            job_id,
            status="done",
            progress=100,
            message="Speaking feedback is ready",
            result=result_payload,
            audio_path=str(final_audio),
            bundle_path=str(bundle),
            error="",
        )
        return result_payload
    except Exception as exc:
        error_text = f"{type(exc).__name__}: {exc}"
        trace = traceback.format_exc()
        try:
            output_root = job_dir(job_id)
            output_root.mkdir(parents=True, exist_ok=True)
            (output_root / "error.txt").write_text(
                error_text + "\n\n" + trace, encoding="utf-8"
            )
            volume.commit()
        except Exception:
            pass
        update_job(
            job_id,
            status="error",
            progress=100,
            message="Speaking evaluation failed",
            error=error_text,
            traceback=trace[-12000:],
        )
        return {"ok": False, "job_id": job_id, "error": error_text}


# ---------------------------------------------------------------------------
# Public HTTPS API used by Tkinter.  No Modal SDK credentials are needed on
# the student's machine; the Tkinter client uses ordinary requests.
# ---------------------------------------------------------------------------
@app.function(
    image=api_image,
    secrets=[service_secret],
    volumes={DATA_MOUNT: volume},
    scaledown_window=30,
)
@modal.asgi_app()
def api():
    from fastapi import Body, FastAPI, File, Form, Header, HTTPException, UploadFile
    from fastapi.responses import FileResponse

    web = FastAPI(title="IELTS Speaking Modal API", version="1.0")

    def check_auth(x_api_key: str | None) -> None:
        configured = os.environ.get("PRONUNCIATION_API_KEY", "").strip()
        if configured and x_api_key != configured:
            raise HTTPException(status_code=401, detail="Invalid x-api-key")

    @web.get("/health")
    async def health() -> dict[str, Any]:
        return {
            "ok": True,
            "service": APP_NAME,
            "upload_then_finalize": True,
            "gpu_scaledown_seconds": 2,
        }

    @web.post("/sessions/start")
    async def start_session(
        body: dict[str, Any] = Body(...),
        x_api_key: str | None = Header(default=None),
    ) -> dict[str, Any]:
        check_auth(x_api_key)

        try:
            test_number = int(body.get("test_number"))
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="test_number must be an integer")
        if not 1 <= test_number <= 99:
            raise HTTPException(status_code=400, detail="test_number must be between 1 and 99")

        raw_expected = body.get("expected_answers")
        if not isinstance(raw_expected, list) or not raw_expected:
            raise HTTPException(status_code=400, detail="expected_answers cannot be empty")

        normalized: list[dict[str, Any]] = []
        indexes: list[int] = []
        valid_parts = {"Part 1", "Part 2", "Part 3"}
        for position, raw_item in enumerate(raw_expected):
            if not isinstance(raw_item, dict):
                raise HTTPException(
                    status_code=400,
                    detail=f"expected_answers[{position}] must be an object",
                )
            try:
                answer_index = int(raw_item.get("answer_index"))
            except (TypeError, ValueError):
                raise HTTPException(
                    status_code=400,
                    detail=f"expected_answers[{position}].answer_index must be an integer",
                )
            if answer_index < 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"expected_answers[{position}].answer_index must be zero or greater",
                )
            part = str(raw_item.get("part") or "").strip()
            question = str(raw_item.get("question") or "").strip()
            if part not in valid_parts:
                raise HTTPException(status_code=400, detail=f"Invalid part: {part}")
            if not question:
                raise HTTPException(
                    status_code=400,
                    detail=f"expected_answers[{position}].question cannot be empty",
                )
            indexes.append(answer_index)
            normalized.append(
                {
                    "answer_index": answer_index,
                    "part": part,
                    "question": question,
                }
            )

        if len(indexes) != len(set(indexes)):
            raise HTTPException(status_code=400, detail="answer_index values must be unique")

        session_id = uuid.uuid4().hex
        path = session_dir(session_id)
        path.mkdir(parents=True, exist_ok=True)
        payload = {
            "session_id": session_id,
            "test_number": test_number,
            "client_version": str(body.get("client_version") or "modal-speaking-v1"),
            "expected_answers": normalized,
            "created_at": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ).isoformat(),
            "finalized_job_id": None,
        }
        write_json(path / "session.json", payload)
        volume.commit()
        return {
            "ok": True,
            "session_id": session_id,
            "expected_count": len(normalized),
        }

    @web.post("/sessions/{session_id}/answers", status_code=201)
    async def upload_answer(
        session_id: str,
        audio: UploadFile = File(...),
        answer_index: int = Form(...),
        part: str = Form(...),
        question: str = Form(...),
        x_api_key: str | None = Header(default=None),
    ) -> dict[str, Any]:
        check_auth(x_api_key)
        volume.reload()
        manifest = load_json(session_dir(session_id) / "session.json")
        if not manifest:
            raise HTTPException(status_code=404, detail="Session not found")
        expected = expected_index_map(manifest)
        if answer_index not in expected:
            raise HTTPException(status_code=400, detail="answer_index is not expected")
        if part != expected[answer_index].get("part"):
            raise HTTPException(status_code=400, detail="part does not match session manifest")
        if question.strip() != str(expected[answer_index].get("question") or "").strip():
            raise HTTPException(status_code=400, detail="question does not match session manifest")

        destination = answer_audio_path(session_id, answer_index)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".upload")
        total = 0
        with temporary.open("wb") as handle:
            while True:
                chunk = await audio.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_AUDIO_BYTES:
                    handle.close()
                    temporary.unlink(missing_ok=True)
                    raise HTTPException(status_code=413, detail="Audio file is too large")
                handle.write(chunk)
        if total <= 44:
            temporary.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail="Uploaded WAV is empty")
        temporary.replace(destination)
        meta = {
            "answer_index": answer_index,
            "part": part,
            "question": question,
            "bytes": total,
            "original_filename": audio.filename,
        }
        write_json(answer_meta_path(session_id, answer_index), meta)
        volume.commit()
        return {
            "ok": True,
            "session_id": session_id,
            "answer_index": answer_index,
            "bytes": total,
            "uploaded_count": len(uploaded_indexes(session_id)),
            "expected_count": len(expected),
            "processing_started": False,
        }

    @web.get("/sessions/{session_id}")
    async def get_session(
        session_id: str,
        x_api_key: str | None = Header(default=None),
    ) -> dict[str, Any]:
        check_auth(x_api_key)
        volume.reload()
        manifest = load_json(session_dir(session_id) / "session.json")
        if not manifest:
            raise HTTPException(status_code=404, detail="Session not found")
        uploaded = uploaded_indexes(session_id)
        expected = sorted(expected_index_map(manifest))
        return {
            "ok": True,
            "session_id": session_id,
            "expected_indexes": expected,
            "uploaded_indexes": uploaded,
            "missing_indexes": [index for index in expected if index not in uploaded],
            "finalized_job_id": manifest.get("finalized_job_id"),
        }

    @web.post("/sessions/{session_id}/finalize", status_code=202)
    async def finalize_session(
        session_id: str,
        x_api_key: str | None = Header(default=None),
    ) -> dict[str, Any]:
        check_auth(x_api_key)
        volume.reload()
        manifest_path = session_dir(session_id) / "session.json"
        manifest = load_json(manifest_path)
        if not manifest:
            raise HTTPException(status_code=404, detail="Session not found")
        expected = sorted(expected_index_map(manifest))
        uploaded = uploaded_indexes(session_id)
        missing = [index for index in expected if index not in uploaded]
        if missing:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "All expected answers must be uploaded before processing starts.",
                    "missing_indexes": missing,
                },
            )
        existing = manifest.get("finalized_job_id")
        if existing:
            return {
                "ok": True,
                "job_id": existing,
                "session_id": session_id,
                "status": (status_store.get(existing, {}) or {}).get("status", "queued"),
                "reused": True,
            }

        job_id = uuid.uuid4().hex
        status_store[job_id] = {
            "job_id": job_id,
            "session_id": session_id,
            "status": "queued",
            "progress": 0,
            "message": "Complete test queued",
            "error": "",
        }
        manifest["finalized_job_id"] = job_id
        write_json(manifest_path, manifest)
        volume.commit()
        process_session.spawn(job_id, session_id)
        return {
            "ok": True,
            "job_id": job_id,
            "session_id": session_id,
            "status": "queued",
            "processing_started": True,
        }

    @web.get("/jobs/{job_id}")
    async def get_job(
        job_id: str,
        x_api_key: str | None = Header(default=None),
    ) -> dict[str, Any]:
        check_auth(x_api_key)
        payload = status_store.get(job_id)
        if not payload:
            raise HTTPException(status_code=404, detail="Job not found or expired")
        return payload

    @web.get("/jobs/{job_id}/audio")
    async def get_audio(
        job_id: str,
        x_api_key: str | None = Header(default=None),
    ):
        check_auth(x_api_key)
        payload = status_store.get(job_id) or {}
        if payload.get("status") != "done":
            raise HTTPException(status_code=409, detail="Job is not complete")
        volume.reload()
        path = Path(payload.get("audio_path") or job_dir(job_id) / "final_feedback.wav")
        if not path.exists():
            raise HTTPException(status_code=404, detail="Final feedback audio not found")
        return FileResponse(path, media_type="audio/wav", filename="final_feedback.wav")

    @web.get("/jobs/{job_id}/download")
    async def get_bundle(
        job_id: str,
        x_api_key: str | None = Header(default=None),
    ):
        check_auth(x_api_key)
        payload = status_store.get(job_id) or {}
        if payload.get("status") != "done":
            raise HTTPException(status_code=409, detail="Job is not complete")
        volume.reload()
        path = Path(
            payload.get("bundle_path")
            or job_dir(job_id) / "ielts_speaking_complete_report.zip"
        )
        if not path.exists():
            raise HTTPException(status_code=404, detail="Result bundle not found")
        return FileResponse(
            path,
            media_type="application/zip",
            filename="ielts_speaking_complete_report.zip",
        )

    return web
