from __future__ import annotations

import json
import os
import random
import re
import sys
import queue
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path
from tkinter import messagebox
import tkinter as tk
from typing import Any, Callable, Mapping

import numpy as np
import sounddevice as sd
import soundfile as sf

from speaking_audio_manifest import load_speaking_audio_manifest
from speaking_feedback_table import save_feedback_reports
from speaking_modal_client import SpeakingAPIError, SpeakingModalClient
from speaking_results_window import play_feedback_audio, show_speaking_results
from speaking_submission_window import SpeakingSubmissionWindow
from speaking_word_report import save_word_report
from speaking_ui_theme import SpeakingTestTheme

CLIENT_VERSION = "modal-speaking-v1.0"
DEFAULT_SPEAKING_SAMPLE_RATE = 16_000
SPEAKING_SAMPLE_RATE_ENV = "IELTS_SPEAKING_SAMPLE_RATE"


def _try_auth_gate(entrypoint: str) -> None:
    """Use the parent project's auth gate when it is available.

    A standalone speaking-folder test remains runnable when the auth portal is
    not present.  This function never exposes or requests Modal credentials.
    """

    for parent in (Path(entrypoint).resolve().parent, *Path(entrypoint).resolve().parents):
        if (parent / "auth_portal").is_dir():
            sys.path.insert(0, str(parent))
            try:
                from auth_portal.entrypoint_gate import guard_entrypoint

                if guard_entrypoint(entrypoint=entrypoint) is None:
                    raise SystemExit
            except ImportError:
                pass
            return


def _base_answers_folder() -> Path:
    override = os.getenv("IELTS_ANSWERS_DIR", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "answers"
    return Path(__file__).resolve().parent / "answers"


def configured_sample_rate(environ: Mapping[str, str] | None = None) -> int:
    """Return the recording rate, defaulting to speech-appropriate 16 kHz."""

    source = os.environ if environ is None else environ
    raw_value = str(source.get(SPEAKING_SAMPLE_RATE_ENV, "")).strip()
    if not raw_value:
        return DEFAULT_SPEAKING_SAMPLE_RATE
    try:
        sample_rate = int(raw_value)
    except ValueError as exc:
        raise ValueError(
            f"{SPEAKING_SAMPLE_RATE_ENV} must be an integer sample rate."
        ) from exc
    if sample_rate < 8_000 or sample_rate > 96_000:
        raise ValueError(
            f"{SPEAKING_SAMPLE_RATE_ENV} must be between 8000 and 96000 Hz."
        )
    return sample_rate


def _parse_max_seconds(time_range: str) -> int:
    numbers = [int(value) for value in re.findall(r"\d+", time_range or "")]
    return max(numbers) if numbers else 30


class SpeakingPracticeApp:
    def __init__(self, root: tk.Tk, test_number: int) -> None:
        self.root = root
        self.test_number = int(test_number)
        (
            self.part_intros,
            self.qa_dict,
            self.questions,
            self.prompt_audio_by_text,
        ) = load_speaking_audio_manifest(__file__, self.test_number)
        self.part2_start_audio = (
            Path(__file__).resolve().parent
            / "audio"
            / f"test{self.test_number}"
            / "audio_part_2_start_speaking (2).wav"
        )
        if not self.part2_start_audio.exists():
            raise FileNotFoundError(f"Part 2 start-speaking audio not found: {self.part2_start_audio}")

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.answers_folder = _base_answers_folder() / f"speaking_test_{self.test_number}_{stamp}"
        self.answers_folder.mkdir(parents=True, exist_ok=True)
        os.environ["IELTS_ANSWERS_DIR"] = str(self.answers_folder)

        self.client = SpeakingModalClient()
        self.session_id: str | None = None
        self.server_session_ready = threading.Event()
        self.server_session_error = ""
        self.upload_threads: dict[int, threading.Thread] = {}
        self.upload_http_lock = threading.Lock()
        self.upload_results: dict[int, dict[str, Any]] = {}
        self.upload_errors: dict[int, str] = {}
        self.final_upload_mode = threading.Event()
        self.local_answer_metadata: dict[int, dict[str, Any]] = {}
        self.job_id: str | None = None

        self.sample_rate = configured_sample_rate()
        self.silence_threshold = float(os.getenv("IELTS_SILENCE_THRESHOLD", "0.01"))
        self.silence_duration = float(os.getenv("IELTS_SILENCE_SECONDS", "5.0"))
        self.recording = False
        self.heard_speech = False
        self.silence_started: float | None = None
        self.recorded_chunks: list[np.ndarray] = []
        self.stream: sd.InputStream | None = None
        self.timer_after_id: str | None = None
        self.current_wav_path: Path | None = None
        self.current_answer_index: int | None = None
        self.finishing_answer = False
        self.finalizing = False
        self.closed = False
        self.next_question_index = 0
        self.part_first_displayed = {"Part 1": False, "Part 2": False, "Part 3": False}
        self.open_notebook_button: tk.Button | None = None
        self.submission_window: SpeakingSubmissionWindow | None = None

        self.theme = SpeakingTestTheme(root, self.proceed_to_next, len(self.questions))
        self.question_label, self.timer_label, self.wave_canvas, self.next_button, _ = self.theme.widgets()
        self.root.title(f"Cambridge IELTS 16 Speaking Test {self.test_number}")
        self.server_label = tk.Label(
            self.theme.control_panel,
            text="Connecting to evaluation server...",
            font=("Segoe UI", 10),
            bg="#071024",
            fg="#9aa5c3",
            padx=14,
        )
        self.server_label.pack(side="left")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.ui_queue: queue.Queue[Callable[[], None]] = queue.Queue()

        self.expected_answers = [
            {
                "answer_index": index,
                "part": self.qa_dict[question]["part"],
                "question": question,
            }
            for index, question in enumerate(self.questions)
        ]
        (self.answers_folder / "expected_answers.json").write_text(
            json.dumps(self.expected_answers, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self.client.save_debug_config(self.answers_folder / "speaking_server_config.json")

        self.animate_waveform()
        self.root.after(40, self._drain_ui_queue)
        self._set_server_label(
            "Recordings stay local — upload starts after the final answer", "#54f0dd"
        )
        self.root.after(200, self.show_next_question)

    def _post_ui(self, callback: Callable[[], None]) -> None:
        """Schedule a Tk callback without calling Tk from a worker thread."""

        if not self.closed:
            self.ui_queue.put(callback)

    def _drain_ui_queue(self) -> None:
        if self.closed:
            return
        for _ in range(100):
            try:
                callback = self.ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                callback()
            except tk.TclError:
                pass
            except Exception as exc:
                print("[UI callback]", repr(exc))
        self.root.after(40, self._drain_ui_queue)

    # ------------------------------------------------------------------
    # Server session and uploads
    # ------------------------------------------------------------------
    def _set_server_label(self, text: str, color: str = "#9aa5c3") -> None:
        if self.closed:
            return
        try:
            self.server_label.config(text=text, fg=color)
        except tk.TclError:
            pass

    def _start_server_session(self) -> None:
        last_error = ""
        for attempt in range(1, 6):
            try:
                payload = self.client.start_session(
                    self.test_number,
                    self.expected_answers,
                    client_version=CLIENT_VERSION,
                )
                self.session_id = str(payload["session_id"])
                (self.answers_folder / "server_session.json").write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                self.server_session_ready.set()
                self._post_ui(
                    lambda: self._set_server_label(
                        "Fresh upload session created — sending saved answers", "#54f0dd"
                    )
                )
                return
            except Exception as exc:
                last_error = repr(exc)
                time.sleep(min(15, attempt * 2))
        self.server_session_error = last_error
        self.server_session_ready.set()
        self._post_ui(
            lambda: self._set_server_label(
                "Server unavailable — recordings are still saved locally", "#ff9a9a"
            )
        )

    def _upload_answer_worker(self, metadata: dict[str, Any]) -> None:
        index = int(metadata["answer_index"])
        self.server_session_ready.wait()
        if not self.session_id:
            self.upload_errors[index] = self.server_session_error or "Server session was not created."
            return

        last_error = ""
        for attempt in range(1, 7):
            if self.final_upload_mode.is_set() and attempt > 1:
                break
            try:
                with self.upload_http_lock:
                    payload = self.client.upload_answer(
                        self.session_id,
                        index,
                        str(metadata["part"]),
                        str(metadata["question"]),
                        str(metadata["local_wav_path"]),
                    )
                self.upload_results[index] = payload
                self.upload_errors.pop(index, None)
                uploaded = len(self.upload_results)
                self._post_ui(
                    lambda count=uploaded: self._set_server_label(
                        f"Uploaded {count}/{len(self.questions)} answers — processing has not started",
                        "#8fb1ff",
                    )
                )
                return
            except Exception as exc:
                last_error = repr(exc)
                if self.final_upload_mode.is_set():
                    break
                time.sleep(min(30, 2**attempt))
        self.upload_errors[index] = last_error
        self._post_ui(
            lambda: self._set_server_label(
                f"Answer {index + 1} upload needs retry; local WAV is safe", "#ffca73"
            )
        )

    def queue_answer_upload(self, metadata: dict[str, Any]) -> None:
        index = int(metadata["answer_index"])
        self.local_answer_metadata[index] = metadata
        thread = threading.Thread(
            target=self._upload_answer_worker,
            args=(metadata,),
            daemon=True,
            name=f"speaking-upload-{index}",
        )
        self.upload_threads[index] = thread
        thread.start()

    # ------------------------------------------------------------------
    # Recorded examiner audio and recording
    # ------------------------------------------------------------------
    def play_audio_file(self, wav_path: str | Path) -> float:
        started = time.monotonic()
        audio, sample_rate = sf.read(str(wav_path), dtype="float32")
        sd.play(audio, sample_rate)
        sd.wait()
        return time.monotonic() - started

    def speak(self, text: str) -> float:
        if not text.strip():
            return 0.0
        path = self.prompt_audio_by_text.get(text)
        if not path:
            print(f"[AUDIO] No bundled examiner audio for: {text[:80]}")
            return 0.0
        return self.play_audio_file(path)

    def start_recording(self, wav_path: Path, answer_index: int, seconds: int) -> None:
        if self.closed or self.finalizing or self.current_answer_index != answer_index:
            return
        self.recording = True
        self.heard_speech = False
        self.silence_started = None
        self.recorded_chunks = []
        self.current_wav_path = wav_path
        self.current_answer_index = answer_index
        self.theme.mark_recording()
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            callback=self.audio_callback,
        )
        self.stream.start()
        self.countdown(seconds, "Speaking", self.finish_current_answer_and_continue)

    def stop_recording(self) -> Path | None:
        if self.timer_after_id:
            try:
                self.root.after_cancel(self.timer_after_id)
            except tk.TclError:
                pass
            self.timer_after_id = None

        path = self.current_wav_path
        if self.recording:
            self.recording = False
            if self.stream is not None:
                try:
                    self.stream.stop()
                    self.stream.close()
                except Exception:
                    pass
                self.stream = None
        if path is None:
            return None

        path.parent.mkdir(parents=True, exist_ok=True)
        if self.recorded_chunks:
            data = np.concatenate(self.recorded_chunks, axis=0)
        else:
            # ElevenLabs accepts audio from 100 ms; keep a skipped answer auditable.
            data = np.zeros((int(self.sample_rate * 0.5), 1), dtype=np.float32)
        sf.write(path, data, self.sample_rate)
        self.recorded_chunks = []
        self.theme.mark_processing()
        return path

    def audio_callback(self, indata, frames, time_info, status) -> None:
        del frames, time_info
        if status:
            print("[MIC]", status)
        if not self.recording:
            return
        self.recorded_chunks.append(indata.copy())
        rms = float(np.sqrt(np.mean(np.square(indata))))
        now = time.monotonic()
        if rms > self.silence_threshold:
            self.heard_speech = True
            self.silence_started = None
            return
        if not self.heard_speech:
            return
        if self.silence_started is None:
            self.silence_started = now
        elif now - self.silence_started >= self.silence_duration:
            self.silence_started = None
            self._post_ui(self.finish_current_answer_and_continue)

    def countdown(self, seconds: int, mode: str, callback) -> None:
        if self.timer_after_id:
            try:
                self.root.after_cancel(self.timer_after_id)
            except tk.TclError:
                pass
        total = max(1, int(seconds))

        def tick(remaining: int) -> None:
            if self.closed or self.finalizing:
                return
            if remaining >= 0:
                self.timer_label.config(text=f"{mode}: {remaining} s")
                self.theme.update_timer(mode, remaining, total)
                self.timer_after_id = self.root.after(1000, lambda: tick(remaining - 1))
            else:
                self.timer_after_id = None
                callback()

        tick(total)

    def animate_waveform(self) -> None:
        if self.closed:
            return
        self.theme.animate_waveform(self.recording)
        self.root.after(50, self.animate_waveform)

    # ------------------------------------------------------------------
    # Question flow
    # ------------------------------------------------------------------
    def open_notebook(self) -> None:
        notebook = tk.Toplevel(self.root)
        notebook.title("Part 2 Notes")
        notebook.geometry("660x440")
        notebook.configure(bg="#071024")
        text = tk.Text(
            notebook,
            wrap="word",
            font=("Segoe UI", 12),
            bg="#f5f7fb",
            fg="#111827",
            padx=12,
            pady=12,
        )
        text.pack(expand=True, fill="both", padx=12, pady=12)
        text.focus_set()

    def show_part2_cue(self, question: str) -> None:
        cue = "\n".join(f"• {item}" for item in self.qa_dict[question].get("cue_points", []))
        self.question_label.config(text=f"Part 2 Cue Card\n\n{question}\n\n{cue}")
        if self.open_notebook_button and self.open_notebook_button.winfo_exists():
            self.open_notebook_button.destroy()
        self.open_notebook_button = tk.Button(
            self.theme.control_panel,
            text="Open Notebook",
            command=self.open_notebook,
            bg="#14205a",
            fg="white",
            activebackground="#1d2d6e",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
        )
        self.open_notebook_button.pack(side="left", padx=(10, 0))

    def start_part2_speaking(self, question: str, answer_index: int) -> None:
        if self.current_answer_index != answer_index or self.closed or self.finalizing:
            return
        if self.open_notebook_button and self.open_notebook_button.winfo_exists():
            self.open_notebook_button.destroy()
        values = [
            int(value)
            for value in re.findall(r"\d+", self.qa_dict[question]["time_range"])
        ]
        minimum = values[0] if values else 60
        maximum = values[-1] if values else 120
        duration = random.randint(minimum, max(minimum, maximum))
        self.question_label.config(
            text=f"Now speak on this topic for up to {duration} seconds:\n\n{question}"
        )

        def play_then_record() -> None:
            self.play_audio_file(self.part2_start_audio)
            self._post_ui(
                lambda: self.start_recording(
                    self.answers_folder / f"answer_{answer_index}.wav",
                    answer_index,
                    duration,
                )
            )

        threading.Thread(target=play_then_record, daemon=True).start()

    def show_next_question(self) -> None:
        if self.closed or self.finalizing:
            return
        if self.next_question_index >= len(self.questions):
            self.begin_finalization()
            return

        answer_index = self.next_question_index
        question = self.questions[answer_index]
        self.next_question_index += 1
        part = self.qa_dict[question]["part"]
        self.current_answer_index = answer_index
        self.current_wav_path = self.answers_folder / f"answer_{answer_index}.wav"
        self.theme.set_question(part, f"{part}: {question}", answer_index)
        self.theme.set_stage("Examiner speaking", "Please listen...", "examiner")

        def play_prompts() -> None:
            if not self.part_first_displayed[part]:
                self.speak(self.part_intros[part])
                self.part_first_displayed[part] = True
            topic_intro = self.qa_dict[question].get("intro")
            if topic_intro:
                self.speak(topic_intro)
            if part == "Part 2":
                self.speak(question)
                self._post_ui(lambda: self._begin_part2_preparation(question, answer_index))
                return
            self.speak(question)
            allowed = _parse_max_seconds(self.qa_dict[question]["time_range"])
            self._post_ui(
                lambda: self.start_recording(
                    self.answers_folder / f"answer_{answer_index}.wav",
                    answer_index,
                    allowed,
                )
            )

        threading.Thread(target=play_prompts, daemon=True).start()

    def _begin_part2_preparation(self, question: str, answer_index: int) -> None:
        self.show_part2_cue(question)
        self.countdown(
            60,
            "Preparation",
            lambda: self.start_part2_speaking(question, answer_index),
        )

    def finish_current_answer_and_continue(self) -> None:
        if self.closed or self.finalizing or self.finishing_answer:
            return
        if self.current_answer_index is None or self.current_wav_path is None:
            return
        self.finishing_answer = True
        try:
            try:
                sd.stop()
            except Exception:
                pass
            index = self.current_answer_index
            question = self.questions[index]
            part = self.qa_dict[question]["part"]
            path = self.stop_recording()
            if path is None or not path.exists():
                path = self.answers_folder / f"answer_{index}.wav"
                sf.write(
                    path,
                    np.zeros((int(self.sample_rate * 0.5), 1), dtype=np.float32),
                    self.sample_rate,
                )
            metadata = {
                "answer_index": index,
                "part": part,
                "question": question,
                "local_wav_path": str(path.resolve()),
                "bytes": path.stat().st_size,
            }
            (self.answers_folder / f"answer_{index}.json").write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            # Keep every answer local during the test. Upload starts only after
            # the final answer, so the server session is fresh and all WAV files
            # can be retried from disk without asking the student to re-record.
            self.local_answer_metadata[index] = metadata
            self._set_server_label(
                f"Saved locally {index + 1}/{len(self.questions)} — upload starts after test",
                "#8fb1ff",
            )
            self.current_answer_index = None
            self.current_wav_path = None
            self.root.after(120, self.show_next_question)
        finally:
            self.finishing_answer = False

    def proceed_to_next(self) -> None:
        if self.finalizing:
            return
        if self.current_answer_index is not None:
            self.finish_current_answer_and_continue()

    # ------------------------------------------------------------------
    # Finalize only after every answer upload has completed.
    # ------------------------------------------------------------------
    def _progress_from_server(self, payload: dict[str, Any]) -> None:
        progress = int(payload.get("progress") or 0)
        message = str(payload.get("message") or payload.get("status") or "Processing")

        def update() -> None:
            self.theme.set_stage("Evaluating complete test", message, "processing")
            self.timer_label.config(text=f"Server progress: {progress}%")
            self._set_server_label(message, "#8fb1ff")
            if self.submission_window is not None:
                self.submission_window.set_evaluation_progress(progress, message)

        self._post_ui(update)

    def begin_finalization(self) -> None:
        if self.finalizing or self.closed:
            return
        self.finalizing = True
        self.final_upload_mode.set()
        self.next_button.config(state="disabled", text="Submitting complete test...")
        self.theme.set_stage(
            "Uploading complete test",
            "Test finished — creating a fresh server session and uploading all saved answers.",
            "processing",
        )
        self.submission_window = SpeakingSubmissionWindow(
            self.root,
            len(self.questions),
            self.answers_folder,
            on_close=self.finish_after_results,
        )
        try:
            self.root.withdraw()
        except tk.TclError:
            pass
        threading.Thread(target=self._finalization_worker, daemon=True).start()

    def _metadata_for_index(self, index: int) -> dict[str, Any]:
        expected = self.expected_answers[index]
        path = self.answers_folder / f"answer_{index}.wav"
        if not path.exists():
            # Preserve the expected answer slot even if the user skipped before
            # recording started. The server can then verify a complete manifest.
            sf.write(
                path,
                np.zeros((int(self.sample_rate * 0.5), 1), dtype=np.float32),
                self.sample_rate,
            )
        metadata = {
            "answer_index": index,
            "part": expected["part"],
            "question": expected["question"],
            "local_wav_path": str(path.resolve()),
            "bytes": path.stat().st_size,
        }
        self.local_answer_metadata[index] = metadata
        return metadata

    def _post_upload_progress(self, uploaded: int, detail: str) -> None:
        total = len(self.questions)

        def update() -> None:
            self._set_server_label(
                f"Uploaded {uploaded}/{total} answers - processing has not started",
                "#8fb1ff",
            )
            if self.submission_window is not None:
                self.submission_window.set_upload_progress(uploaded, total, detail)

        self._post_ui(update)

    def _upload_one_for_final_sync(self, metadata: dict[str, Any]) -> dict[str, Any]:
        """Upload one saved WAV and keep retrying transient failures until it is safe.

        A transport timeout does not necessarily mean Modal failed to store the
        file. After every failed attempt we ask the session endpoint whether the
        answer index is already present. If it is, we continue without uploading
        the same WAV again. Permanent 4xx errors are surfaced immediately.
        """
        if not self.session_id:
            raise SpeakingAPIError("Speaking session is unavailable.")

        index = int(metadata["answer_index"])
        answer_number = index + 1
        attempt = 0
        last_error: Exception | None = None

        while not self.closed:
            attempt += 1
            try:
                self._post_upload_progress(
                    len(self.upload_results),
                    f"Uploading saved answer {answer_number} — attempt {attempt}...",
                )
                with self.upload_http_lock:
                    payload = self.client.upload_answer(
                        self.session_id,
                        index,
                        str(metadata["part"]),
                        str(metadata["question"]),
                        str(metadata["local_wav_path"]),
                    )
                self.upload_results[index] = payload
                self.upload_errors.pop(index, None)
                return payload
            except Exception as exc:
                last_error = exc
                if self._is_session_404(exc):
                    raise

                text = str(exc).lower()
                permanent_markers = (
                    "http 400",
                    "http 401",
                    "http 403",
                    "http 413",
                    "answer_index is not expected",
                    "part does not match",
                    "question does not match",
                    "invalid x-api-key",
                )
                if any(marker in text for marker in permanent_markers):
                    raise

                # The client may have timed out after the server already committed
                # the WAV. Verify before sending the same file again.
                try:
                    status = self.client.session_status(self.session_id)
                    server_uploaded = {
                        int(value) for value in status.get("uploaded_indexes") or []
                    }
                    if index in server_uploaded:
                        payload = {
                            "ok": True,
                            "session_id": self.session_id,
                            "answer_index": index,
                            "uploaded_count": len(server_uploaded),
                            "processing_started": False,
                            "recovered_after_timeout": True,
                        }
                        self.upload_results[index] = payload
                        self.upload_errors.pop(index, None)
                        self._post_upload_progress(
                            len(server_uploaded),
                            f"Answer {answer_number} is already safely stored on Modal. Continuing...",
                        )
                        return payload
                except Exception as verify_exc:
                    if self._is_session_404(verify_exc):
                        raise verify_exc

                delay = min(20, max(3, attempt * 2))
                self.upload_errors[index] = repr(last_error)
                self._post_upload_progress(
                    len(self.upload_results),
                    f"Answer {answer_number} upload timed out/network failed. Retrying automatically in {delay}s (attempt {attempt + 1}). Local WAV is safe.",
                )
                time.sleep(delay)

        raise SpeakingAPIError(
            f"Upload stopped before answer {answer_number} was confirmed: {last_error!r}"
        )

    @staticmethod
    def _is_session_404(exc: Exception) -> bool:
        text = str(exc).lower()
        return "http 404" in text or "session not found" in text

    def _create_fresh_session_for_final_upload(self) -> None:
        """Create the server session only after the speaking test is complete."""
        self.session_id = None
        self.server_session_error = ""
        self.server_session_ready.clear()
        self._post_upload_progress(
            0,
            "Creating a fresh upload session. Your WAV files remain safely on this computer...",
        )
        self._start_server_session()
        if not self.session_id:
            raise SpeakingAPIError(
                "The Modal speaking session could not be created. All WAV files are safe in:\n"
                + str(self.answers_folder)
                + "\n\n"
                + (self.server_session_error or "Unknown connection error")
            )

    def _ensure_all_answers_uploaded(self) -> None:
        # Rebuild metadata directly from the local WAV files. Nothing depends on
        # an upload thread having succeeded during the live speaking test.
        for index in range(len(self.questions)):
            self._metadata_for_index(index)

        # If a server session ever returns 404, automatically create a new one
        # and resend the locally saved WAV files. The student never re-records.
        last_error: Exception | None = None
        for session_attempt in range(1, 4):
            if not self.session_id:
                self._create_fresh_session_for_final_upload()

            try:
                # Resume from what Modal already has. This avoids resending WAVs
                # after a transient failure or a manual retry of final submission.
                status = self.client.session_status(self.session_id)
                uploaded: set[int] = {
                    int(value) for value in status.get("uploaded_indexes") or []
                }
                self._post_upload_progress(
                    len(uploaded),
                    f"Resuming upload: {len(uploaded)}/{len(self.questions)} answers already safely stored on Modal.",
                )

                for position, index in enumerate(range(len(self.questions)), start=1):
                    if index in uploaded:
                        continue
                    metadata = self.local_answer_metadata[index]
                    self._post_upload_progress(
                        len(uploaded),
                        f"Uploading saved answer {index + 1} ({position}/{len(self.questions)})...",
                    )
                    self._upload_one_for_final_sync(metadata)
                    uploaded.add(index)
                    self._post_upload_progress(
                        len(uploaded),
                        f"Answer {index + 1} uploaded successfully.",
                    )

                # Always verify against the server before allowing AI processing.
                for verification_round in range(1, 4):
                    status = self.client.session_status(self.session_id)
                    uploaded = {int(value) for value in status.get("uploaded_indexes") or []}
                    missing = [
                        index for index in range(len(self.questions)) if index not in uploaded
                    ]
                    self._post_upload_progress(
                        len(uploaded),
                        f"Verification {verification_round}: {len(uploaded)}/{len(self.questions)} safely stored on server.",
                    )
                    if not missing:
                        return

                    for index in missing:
                        self._post_upload_progress(
                            len(uploaded),
                            f"Retrying saved answer {index + 1} from local WAV...",
                        )
                        self._upload_one_for_final_sync(self.local_answer_metadata[index])
                        uploaded.add(index)

                raise SpeakingAPIError(
                    "The server still reports missing answer audio after automatic retries. "
                    "All local WAV files remain safe in the answers folder."
                )
            except Exception as exc:
                last_error = exc
                if self._is_session_404(exc) and session_attempt < 3:
                    self._post_upload_progress(
                        0,
                        "Server session was not found (404). Creating a new session and retrying automatically...",
                    )
                    self.session_id = None
                    self.server_session_ready.clear()
                    self.upload_results.clear()
                    self.upload_errors.clear()
                    time.sleep(2)
                    continue
                raise

        raise SpeakingAPIError(
            f"Could not create a stable upload session after automatic retries: {last_error!r}. "
            "All local WAV files remain safe."
        )

    def _finalization_worker(self) -> None:
        try:
            # Create a session only when one does not already exist. If a previous
            # final-upload attempt timed out, reuse the same session and resume from
            # the indexes Modal already confirms instead of starting from zero.
            if not self.session_id:
                self._create_fresh_session_for_final_upload()
            else:
                try:
                    self.client.session_status(self.session_id)
                except Exception as exc:
                    if self._is_session_404(exc):
                        self._create_fresh_session_for_final_upload()
                    else:
                        raise
            self._ensure_all_answers_uploaded()
            self._post_ui(
                lambda: self.submission_window.set_upload_complete(len(self.questions))
                if self.submission_window is not None
                else None
            )

            finalized = None
            for finalize_attempt in range(1, 4):
                try:
                    finalized = self.client.finalize(self.session_id)
                    break
                except Exception as exc:
                    if self._is_session_404(exc) and finalize_attempt < 3:
                        self._post_upload_progress(
                            0,
                            "Server session disappeared before finalization (404). Recreating it and restoring all saved WAVs automatically...",
                        )
                        self.session_id = None
                        self.server_session_ready.clear()
                        self.upload_results.clear()
                        self.upload_errors.clear()
                        self._create_fresh_session_for_final_upload()
                        self._ensure_all_answers_uploaded()
                        continue
                    raise
            if not isinstance(finalized, dict):
                raise SpeakingAPIError("The speaking test could not be finalized after automatic retries.")
            self.job_id = str(finalized["job_id"])
            (self.answers_folder / "server_job.json").write_text(
                json.dumps(finalized, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            result = self.client.poll_until_done(
                self.job_id,
                poll_seconds=4.0,
                progress_callback=self._progress_from_server,
                overall_timeout=None,
            )
            for answer in result.get("answers") or []:
                index = int(answer.get("answer_index", 0))
                answer["local_wav_path"] = str(
                    (self.answers_folder / f"answer_{index}.wav").resolve()
                )
            result_path = self.answers_folder / "speaking_result.json"
            result_path.write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
            )

            final_audio = self.client.download_final_audio(
                self.job_id, self.answers_folder / "final_feedback.wav"
            )
            bundle = self.client.download_bundle(
                self.job_id,
                self.answers_folder / "ielts_speaking_complete_report.zip",
            )
            reports = save_feedback_reports(
                self.answers_folder,
                result.get("answers") or [],
                result.get("overall_long_report") or result.get("overall_short_summary") or "",
            )
            word_report = save_word_report(
                self.answers_folder / "IELTS_Speaking_Feedback.docx",
                result,
            )
            # Keep the downloaded server bundle, but also place the locally created
            # Word report inside that ZIP so the student has one complete package.
            try:
                with zipfile.ZipFile(bundle, "a", compression=zipfile.ZIP_DEFLATED) as archive:
                    archive.write(word_report, arcname=word_report.name)
            except Exception as zip_exc:
                print("[REPORT ZIP]", repr(zip_exc))
            reports.update(
                {
                    "final_audio": str(final_audio),
                    "server_bundle": str(bundle),
                    "output_folder": str(self.answers_folder),
                    "word_report": str(word_report),
                }
            )
            result["final_audio_path"] = str(final_audio)
            result["local_bundle_path"] = str(bundle)
            result_path.write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            self._post_ui(lambda: self._show_finished(result, reports))
        except Exception as exc:
            error_path = self.answers_folder / "submission_error.txt"
            error_path.write_text(repr(exc), encoding="utf-8")
            self._post_ui(lambda exc=exc: self._show_finalization_error(exc))

    def _show_finished(self, result: dict[str, Any], reports: dict[str, str]) -> None:
        self._set_server_label("Complete report downloaded", "#54f0dd")
        self.timer_label.config(text="Evaluation complete")
        if self.submission_window is not None:
            self.submission_window.set_finished(
                reports["word_report"],
                reports["final_audio"],
                play_feedback_audio,
            )
        show_speaking_results(
            self.root,
            result,
            reports,
            on_close=None,
        )

    def _show_finalization_error(self, exc: Exception) -> None:
        self.finalizing = False
        self.final_upload_mode.clear()
        if self.submission_window is not None:
            try:
                self.submission_window.set_error(str(exc))
                self.submission_window.close()
            except Exception:
                pass
            self.submission_window = None
        try:
            self.root.deiconify()
        except tk.TclError:
            pass
        self.next_button.config(state="normal", text="Retry final submission")
        self.next_button.config(command=self.begin_finalization)
        self.theme.set_stage(
            "Submission needs attention",
            "Your local recordings are safe. Retry after checking the message.",
            "processing",
        )
        self._set_server_label("Submission failed — local WAV files are safe", "#ff9a9a")
        messagebox.showerror(
            "IELTS Speaking submission",
            f"{exc}\n\nAll answer WAV files remain in:\n{self.answers_folder}",
        )

    def finish_after_results(self) -> None:
        marker = os.getenv("IELTS_SKILL_COMPLETION_MARKER", "").strip()
        if marker:
            try:
                Path(marker).write_text("completed\n", encoding="utf-8")
            except OSError:
                pass
        self.close()

    def close(self) -> None:
        if self.closed:
            return
        self.closed = True
        try:
            if self.stream is not None:
                self.stream.stop()
                self.stream.close()
        except Exception:
            pass
        try:
            self.root.destroy()
        except tk.TclError:
            pass


def run_speaking_test(test_number: int) -> None:
    _try_auth_gate(__file__)
    root = tk.Tk()
    try:
        SpeakingPracticeApp(root, test_number)
    except Exception as exc:
        messagebox.showerror("IELTS Speaking", str(exc), parent=root)
        root.destroy()
        raise
    root.mainloop()
