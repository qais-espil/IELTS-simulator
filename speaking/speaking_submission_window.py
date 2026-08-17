from __future__ import annotations

import math
import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


BG = "#050917"
PANEL = "#0b1530"
CARD = "#101a36"
TEXT = "#eef4ff"
MUTED = "#9aa5c3"
BLUE = "#4f73ff"
CYAN = "#54f0dd"
WARNING = "#ffca73"
ERROR = "#ff9a9a"
REQUIRED_UPLOAD_MBPS = 5.0


def estimate_upload_seconds(total_bytes: int, upload_mbps: float) -> float:
    """Return upload time using bytes and decimal megabits per second.

    Keeping this calculation separate from the UI prevents comparing unlike
    units (for example, minutes directly with Mbps).
    """

    if total_bytes < 0:
        raise ValueError("total_bytes cannot be negative")
    if not math.isfinite(upload_mbps) or upload_mbps <= 0:
        raise ValueError("upload_mbps must be a positive finite number")
    return (int(total_bytes) * 8) / (float(upload_mbps) * 1_000_000)


def format_upload_duration(seconds: float) -> str:
    """Format an upload estimate without implying server-processing time."""

    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("seconds must be a non-negative finite number")
    if seconds < 60:
        return "Under 1 min"
    minutes = max(1, math.ceil(seconds / 60))
    return f"About {minutes} min"


def format_upload_speed(upload_mbps: float) -> str:
    if not math.isfinite(upload_mbps) or upload_mbps <= 0:
        raise ValueError("upload_mbps must be a positive finite number")
    value = f"{upload_mbps:g}"
    return f"{value} Mbps"


def saved_answer_audio_bytes(output_folder: str | Path, total_answers: int) -> int:
    """Return the bytes in the expected ``answer_N.wav`` files only."""

    folder = Path(output_folder).expanduser()
    total = 0
    for answer_index in range(max(0, int(total_answers))):
        path = folder / f"answer_{answer_index}.wav"
        try:
            if path.is_file():
                total += path.stat().st_size
        except OSError:
            # A recording may be replaced between the existence and stat calls.
            # The next progress update refreshes the estimate.
            continue
    return total


def _open_path(path: str | Path) -> None:
    target = str(Path(path).expanduser().resolve())
    try:
        if sys.platform.startswith("win"):
            os.startfile(target)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", target])
        else:
            subprocess.Popen(["xdg-open", target])
    except Exception as exc:
        messagebox.showerror("Open file", f"Could not open:\n{target}\n\n{exc}")


class SpeakingSubmissionWindow:
    """Dedicated post-test window for upload, evaluation, and report download."""

    def __init__(self, root: tk.Misc, total_answers: int, output_folder: str | Path, on_close=None) -> None:
        self.root = root
        self.total_answers = max(1, int(total_answers))
        self.output_folder = str(Path(output_folder).expanduser().resolve())
        self.word_report_path = ""
        self.audio_path = ""
        self._play_callback = None
        self._on_close = on_close
        self._finished = False

        self.window = tk.Toplevel(root)
        self.window.title("IELTS Speaking - Submitting Complete Test")
        self.window.geometry("1000x680")
        self.window.minsize(880, 600)
        self.window.configure(bg=BG)
        self.window.protocol("WM_DELETE_WINDOW", self._close_request)
        try:
            self.window.state("zoomed")
        except tk.TclError:
            pass

        style = ttk.Style(self.window)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Speaking.Horizontal.TProgressbar",
            troughcolor="#18213c",
            background=CYAN,
            bordercolor="#18213c",
            lightcolor=CYAN,
            darkcolor=CYAN,
            thickness=14,
        )

        header = tk.Frame(self.window, bg=PANEL, height=105)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="IELTS Speaking Test",
            font=("Segoe UI", 20, "bold"),
            fg=TEXT,
            bg=PANEL,
        ).pack(side="left", padx=34, pady=28)
        tk.Label(
            header,
            text="Complete Test Submission",
            font=("Segoe UI", 12),
            fg=MUTED,
            bg=PANEL,
        ).pack(side="left", pady=31)

        body = tk.Frame(self.window, bg=BG)
        body.pack(fill="both", expand=True, padx=60, pady=(24, 18))

        self.title_label = tk.Label(
            body,
            text="Uploading your complete speaking test",
            font=("Segoe UI", 25, "bold"),
            fg=CYAN,
            bg=BG,
        )
        self.title_label.pack(pady=(0, 10))

        self.message_label = tk.Label(
            body,
            text=(
                "The speaking test is finished. Your recordings were kept locally during the test.\n"
                "Now all saved WAV files are uploaded and verified before AI processing starts."
            ),
            font=("Segoe UI", 12),
            fg=MUTED,
            bg=BG,
            justify="center",
        )
        self.message_label.pack(pady=(0, 16))

        upload_metrics = tk.Frame(body, bg=BG)
        upload_metrics.pack(fill="x", padx=80, pady=(0, 16))
        upload_metrics.columnconfigure(0, weight=1, uniform="upload-metric")
        upload_metrics.columnconfigure(1, weight=1, uniform="upload-metric")

        self.upload_time_value = self._build_upload_metric(
            upload_metrics,
            column=0,
            title="Estimated upload time",
            value="Calculating...",
            caption="At the required upload speed",
        )
        self._build_upload_metric(
            upload_metrics,
            column=1,
            title="Required upload speed",
            value=format_upload_speed(REQUIRED_UPLOAD_MBPS),
            caption="Recommended minimum connection",
        )
        self._refresh_upload_estimate()

        card = tk.Frame(body, bg=CARD, highlightbackground="#223665", highlightthickness=1)
        card.pack(fill="x", padx=80, pady=(0, 16))

        self.count_label = tk.Label(
            card,
            text=f"Uploaded 0/{self.total_answers} answers",
            font=("Segoe UI", 16, "bold"),
            fg=TEXT,
            bg=CARD,
        )
        self.count_label.pack(pady=(24, 8))

        self.progress = ttk.Progressbar(
            card,
            style="Speaking.Horizontal.TProgressbar",
            maximum=100,
            value=0,
        )
        self.progress.pack(fill="x", padx=42, pady=(8, 14))

        self.detail_label = tk.Label(
            card,
            text="Preparing a fresh upload session...",
            font=("Segoe UI", 11),
            fg="#8fb1ff",
            bg=CARD,
        )
        self.detail_label.pack(pady=(0, 24))

        note = tk.Frame(body, bg="#09132d", highlightbackground="#1c2d5a", highlightthickness=1)
        note.pack(fill="x", padx=80, pady=(0, 16))
        tk.Label(
            note,
            text="Your original WAV recordings remain in your local answers folder throughout this process.",
            font=("Segoe UI", 10),
            fg="#b6c5e8",
            bg="#09132d",
            pady=14,
        ).pack()

        self.ready_card = tk.Frame(body, bg="#0d1d34", highlightbackground="#2c7069", highlightthickness=1)
        self.ready_title = tk.Label(
            self.ready_card,
            text="Word feedback report",
            font=("Segoe UI", 15, "bold"),
            fg=TEXT,
            bg="#0d1d34",
        )
        self.ready_title.pack(pady=(18, 5))
        self.ready_message = tk.Label(
            self.ready_card,
            text="The Word report will be created automatically after evaluation finishes.",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg="#0d1d34",
        )
        self.ready_message.pack(pady=(0, 12))

        button_row = tk.Frame(self.ready_card, bg="#0d1d34")
        button_row.pack(pady=(0, 18))
        self.word_button = tk.Button(
            button_row,
            text="W   Open Word report",
            state="disabled",
            command=self.open_word_report,
            bg="#214eb5",
            fg="white",
            disabledforeground="#7583a8",
            activebackground="#315fd0",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=18,
            pady=10,
        )
        self.word_button.pack(side="left", padx=6)

        self.folder_button = tk.Button(
            button_row,
            text="Open results folder",
            command=lambda: _open_path(self.output_folder),
            bg="#17234a",
            fg="white",
            activebackground="#23376a",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
        )
        self.folder_button.pack(side="left", padx=6)

        self.audio_button = tk.Button(
            button_row,
            text="Play spoken feedback",
            state="disabled",
            command=self._play_audio,
            bg="#17234a",
            fg="white",
            disabledforeground="#7583a8",
            activebackground="#23376a",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
        )
        self.audio_button.pack(side="left", padx=6)

        self.close_button = tk.Button(
            button_row,
            text="Close",
            state="disabled",
            command=self._close_request,
            bg="#2a334e",
            fg="white",
            disabledforeground="#7583a8",
            activebackground="#394463",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
        )
        self.close_button.pack(side="left", padx=6)

        self.ready_card.pack(fill="x", padx=80, pady=(0, 16))

    def _build_upload_metric(
        self,
        parent: tk.Misc,
        *,
        column: int,
        title: str,
        value: str,
        caption: str,
    ) -> tk.Label:
        card = tk.Frame(
            parent,
            bg="#0d1731",
            highlightbackground="#223665",
            highlightthickness=1,
        )
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=(0, 6) if column == 0 else (6, 0),
        )
        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 10, "bold"),
            fg="#b6c5e8",
            bg="#0d1731",
        ).pack(pady=(11, 2))
        value_label = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 17, "bold"),
            fg=CYAN,
            bg="#0d1731",
        )
        value_label.pack(pady=(0, 1))
        tk.Label(
            card,
            text=caption,
            font=("Segoe UI", 9),
            fg=MUTED,
            bg="#0d1731",
        ).pack(pady=(0, 10))
        return value_label

    def _refresh_upload_estimate(self) -> None:
        total_bytes = saved_answer_audio_bytes(self.output_folder, self.total_answers)
        if total_bytes <= 0:
            estimate = "Calculating..."
        else:
            estimate = format_upload_duration(
                estimate_upload_seconds(total_bytes, REQUIRED_UPLOAD_MBPS)
            )
        self.upload_time_value.config(text=estimate)

    def _close_request(self) -> None:
        if self._finished:
            try:
                self.window.destroy()
            finally:
                if self._on_close:
                    self._on_close()
            return
        self._block_close()

    def _block_close(self) -> None:
        messagebox.showinfo(
            "Speaking submission",
            "Please keep this window open until the current upload/evaluation step finishes.\n\n"
            "Your answer WAV files are already saved locally.",
            parent=self.window,
        )

    def set_upload_progress(self, uploaded: int, total: int, detail: str = "") -> None:
        total = max(1, int(total))
        uploaded = max(0, min(int(uploaded), total))
        pct = int(uploaded / total * 100)
        self._refresh_upload_estimate()
        self.title_label.config(text="Uploading your complete speaking test", fg=CYAN)
        self.count_label.config(text=f"Uploaded {uploaded}/{total} answers")
        self.progress.config(value=pct)
        self.detail_label.config(text=detail or "Uploading saved answer files...", fg="#8fb1ff")

    def set_upload_complete(self, total: int) -> None:
        self.title_label.config(text="All answer audio is safely uploaded", fg=CYAN)
        self.count_label.config(text=f"Uploaded {total}/{total} answers")
        self.progress.config(value=100)
        self.detail_label.config(
            text="Upload verification complete. AI evaluation is starting now.",
            fg=CYAN,
        )

    def set_evaluation_progress(self, progress: int, message: str) -> None:
        progress = max(0, min(int(progress), 100))
        self.title_label.config(text="Evaluating your complete speaking test", fg=CYAN)
        self.count_label.config(text=f"Evaluation progress: {progress}%")
        self.progress.config(value=progress)
        self.detail_label.config(text=message or "Processing...", fg="#8fb1ff")

    def set_error(self, message: str) -> None:
        self.title_label.config(text="Submission needs attention", fg=ERROR)
        self.detail_label.config(text=message, fg=ERROR)

    def set_finished(
        self,
        word_report_path: str | Path,
        audio_path: str | Path,
        play_callback,
    ) -> None:
        self.word_report_path = str(Path(word_report_path).expanduser().resolve())
        self.audio_path = str(Path(audio_path).expanduser().resolve())
        self._play_callback = play_callback
        self.title_label.config(text="Your speaking feedback is ready", fg=CYAN)
        self.count_label.config(text="Evaluation complete")
        self.progress.config(value=100)
        self.detail_label.config(
            text="The Word report and spoken final feedback have been downloaded to your computer.",
            fg=CYAN,
        )
        self.ready_message.config(
            text="Finished - you can now open the Word feedback file.",
            fg="#bcefe8",
        )
        self._finished = True
        self.word_button.config(state="normal")
        self.audio_button.config(state="normal")
        self.close_button.config(state="normal")
        self.window.protocol("WM_DELETE_WINDOW", self._close_request)

    def open_word_report(self) -> None:
        if not self.word_report_path or not Path(self.word_report_path).exists():
            messagebox.showwarning(
                "Word report",
                "The Word feedback report is not available yet.",
                parent=self.window,
            )
            return
        _open_path(self.word_report_path)

    def _play_audio(self) -> None:
        if self._play_callback and self.audio_path:
            self._play_callback(self.audio_path)

    def close(self) -> None:
        try:
            self.window.destroy()
        except tk.TclError:
            pass
