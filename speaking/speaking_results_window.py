from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any, Callable

try:
    from .speaking_feedback_table import LONG_COLUMNS, SHORT_COLUMNS, build_feedback_rows
except ImportError:  # Supports the standalone Speaking launchers.
    from speaking_feedback_table import LONG_COLUMNS, SHORT_COLUMNS, build_feedback_rows


BG = "#f4f6f8"
SURFACE = "#ffffff"
HEADER_BG = "#eef2f5"
BORDER = "#d4dbe3"
TEXT = "#172033"
MUTED = "#667085"
BLUE = "#2864d7"
BLUE_DARK = "#1f4faa"
PLAYER_BG = "#172033"
PLAYER_TRACK = "#667085"
PLAYER_PROGRESS = "#4f8cff"
PLAYER_TEXT = "#f8fafc"

_ACTIVE_TIMELINE_PLAYER: "AudioTimelinePlayer | None" = None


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


def play_feedback_audio(audio_path: str | Path) -> None:
    if _ACTIVE_TIMELINE_PLAYER is not None:
        _ACTIVE_TIMELINE_PLAYER.pause()
    path = Path(audio_path)
    if not path.exists():
        messagebox.showwarning("Audio playback", f"Audio file not found:\n{path}")
        return

    def worker() -> None:
        try:
            import sounddevice as sd
            import soundfile as sf

            data, sample_rate = sf.read(path, dtype="float32")
            sd.play(data, sample_rate)
            sd.wait()
        except Exception:
            _open_path(path)

    threading.Thread(target=worker, daemon=True).start()


def stop_audio_playback() -> None:
    if _ACTIVE_TIMELINE_PLAYER is not None:
        _ACTIVE_TIMELINE_PLAYER.pause()
        return
    try:
        import sounddevice as sd

        sd.stop()
    except Exception:
        pass


def _format_time(seconds: float) -> str:
    total_seconds = max(0, int(seconds))
    minutes, remaining_seconds = divmod(total_seconds, 60)
    return f"{minutes}:{remaining_seconds:02d}"


class AudioTimelinePlayer(tk.Frame):
    """Compact recording player with pause, stop, progress, and seeking."""

    def __init__(self, parent: tk.Misc, audio_path: str | Path, *, bg: str) -> None:
        super().__init__(parent, bg=bg)
        self.audio_path = Path(audio_path) if audio_path else Path("answer.wav")
        self.duration = self._audio_duration()
        self.position = tk.DoubleVar(value=0.0)
        self._playing = False
        self._seeking = False
        self._started_at = 0.0
        self._start_position = 0.0
        self._after_id: str | None = None

        player = tk.Frame(
            self,
            bg=PLAYER_BG,
            highlightbackground="#334155",
            highlightthickness=1,
        )
        player.pack(fill="x")
        self.play_button = tk.Button(
            player,
            text="▶",
            command=self._toggle_play,
            bg=PLAYER_BG,
            fg=PLAYER_TEXT,
            activebackground="#24324a",
            activeforeground=PLAYER_TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI Symbol", 12, "bold"),
            width=3,
            padx=3,
            pady=9,
            cursor="hand2",
        )
        self.play_button.pack(side="left", padx=(5, 2))

        self.timeline = tk.Canvas(
            player,
            height=38,
            bg=PLAYER_BG,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.timeline.pack(side="left", fill="x", expand=True, padx=(2, 3))
        self.timeline.bind("<Configure>", lambda _event: self._draw_timeline())
        self.timeline.bind("<ButtonPress-1>", self._begin_seek)
        self.timeline.bind("<B1-Motion>", self._drag_seek)
        self.timeline.bind("<ButtonRelease-1>", self._finish_seek)

        self.time_label = tk.Label(
            player,
            text=f"0:00 / {_format_time(self.duration)}",
            bg=PLAYER_BG,
            fg="#cbd5e1",
            font=("Segoe UI", 8),
        )
        self.time_label.pack(side="right", padx=(3, 8))

        self.bind("<Destroy>", self._on_destroy, add="+")
        self.after_idle(self._draw_timeline)

    def _audio_duration(self) -> float:
        if not self.audio_path.is_file():
            return 0.0
        try:
            import soundfile as sf

            info = sf.info(self.audio_path)
            return float(info.frames) / float(info.samplerate)
        except Exception:
            return 0.0

    def _load_audio(self):
        import soundfile as sf

        return sf.read(self.audio_path, dtype="float32")

    def _toggle_play(self) -> None:
        if self._playing:
            self.pause()
        else:
            self.play()

    def play(self) -> None:
        start_position = float(self.position.get())
        if self.duration and start_position >= self.duration:
            start_position = 0.0
            self.position.set(0.0)
        self._play_from(start_position)

    def _play_from(self, start_position: float) -> None:
        global _ACTIVE_TIMELINE_PLAYER

        if _ACTIVE_TIMELINE_PLAYER is not None and _ACTIVE_TIMELINE_PLAYER is not self:
            _ACTIVE_TIMELINE_PLAYER.pause()
        if not self.audio_path.is_file():
            messagebox.showwarning(
                "Audio playback",
                f"Audio file not found:\n{self.audio_path.name}",
                parent=self.winfo_toplevel(),
            )
            return
        try:
            import sounddevice as sd

            data, sample_rate = self._load_audio()
            start_frame = min(len(data), max(0, int(start_position * sample_rate)))
            sd.stop()
            sd.play(data[start_frame:], sample_rate)
        except Exception as exc:
            messagebox.showerror(
                "Audio playback",
                f"Could not play {self.audio_path.name}.\n\n{exc}",
                parent=self.winfo_toplevel(),
            )
            return

        _ACTIVE_TIMELINE_PLAYER = self
        self._playing = True
        self._start_position = start_position
        self._started_at = time.monotonic()
        self.play_button.configure(text="❚❚")
        self._schedule_progress_update()

    def pause(self) -> None:
        global _ACTIVE_TIMELINE_PLAYER

        if self._playing:
            elapsed = time.monotonic() - self._started_at
            self.position.set(min(self.duration, self._start_position + elapsed))
            try:
                import sounddevice as sd

                sd.stop()
            except Exception:
                pass
        self._playing = False
        self.play_button.configure(text="▶")
        self._cancel_progress_update()
        if _ACTIVE_TIMELINE_PLAYER is self:
            _ACTIVE_TIMELINE_PLAYER = None

    def stop(self) -> None:
        self.pause()
        self.position.set(0.0)
        self._update_time_label(0.0)

    def _begin_seek(self, _event) -> None:
        self._seeking = True
        if self._playing:
            self.pause()
        self._seek_to_pointer(_event.x)

    def _drag_seek(self, event) -> None:
        self._seek_to_pointer(event.x)

    def _finish_seek(self, event) -> None:
        self._seek_to_pointer(event.x)
        self._seeking = False

    def _seek_to_pointer(self, pointer_x: int) -> None:
        width = max(1, self.timeline.winfo_width())
        track_start = 8
        track_end = max(track_start + 1, width - 8)
        fraction = (pointer_x - track_start) / (track_end - track_start)
        selected_position = max(0.0, min(self.duration, fraction * self.duration))
        self.position.set(selected_position)
        self._update_time_label(selected_position)

    def _draw_timeline(self) -> None:
        if not self.timeline.winfo_exists():
            return
        width = max(20, self.timeline.winfo_width())
        y = 19
        track_start = 8
        track_end = width - 8
        duration = max(self.duration, 0.001)
        fraction = max(0.0, min(1.0, float(self.position.get()) / duration))
        progress_x = track_start + ((track_end - track_start) * fraction)
        self.timeline.delete("all")
        self.timeline.create_line(
            track_start,
            y,
            track_end,
            y,
            fill=PLAYER_TRACK,
            width=5,
            capstyle="round",
        )
        self.timeline.create_line(
            track_start,
            y,
            progress_x,
            y,
            fill=PLAYER_PROGRESS,
            width=5,
            capstyle="round",
        )
        self.timeline.create_oval(
            progress_x - 6,
            y - 6,
            progress_x + 6,
            y + 6,
            fill=PLAYER_PROGRESS,
            outline=PLAYER_TEXT,
            width=1,
        )

    def _update_time_label(self, position: float) -> None:
        self.time_label.configure(
            text=f"{_format_time(position)} / {_format_time(self.duration)}"
        )
        self._draw_timeline()

    def _schedule_progress_update(self) -> None:
        self._cancel_progress_update()
        self._after_id = self.after(100, self._update_progress)

    def _update_progress(self) -> None:
        self._after_id = None
        if not self._playing:
            return
        position = min(
            self.duration,
            self._start_position + (time.monotonic() - self._started_at),
        )
        if not self._seeking:
            self.position.set(position)
            self._update_time_label(position)
        if position >= self.duration:
            global _ACTIVE_TIMELINE_PLAYER

            self._playing = False
            self.play_button.configure(text="▶")
            if _ACTIVE_TIMELINE_PLAYER is self:
                _ACTIVE_TIMELINE_PLAYER = None
            return
        self._schedule_progress_update()

    def _cancel_progress_update(self) -> None:
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None

    def _on_destroy(self, event) -> None:
        global _ACTIVE_TIMELINE_PLAYER

        if event.widget is self:
            self._cancel_progress_update()
            if _ACTIVE_TIMELINE_PLAYER is self:
                try:
                    import sounddevice as sd

                    sd.stop()
                except Exception:
                    pass
                _ACTIVE_TIMELINE_PLAYER = None


def _action_button(
    parent: tk.Misc,
    text: str,
    command: Callable[[], None],
    *,
    primary: bool = False,
) -> tk.Button:
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=BLUE if primary else SURFACE,
        fg="white" if primary else TEXT,
        activebackground=BLUE_DARK if primary else "#e8edf3",
        activeforeground="white" if primary else TEXT,
        highlightbackground=BLUE if primary else BORDER,
        highlightthickness=1,
        relief="flat",
        bd=0,
        font=("Segoe UI", 10, "bold"),
        padx=14,
        pady=8,
        cursor="hand2",
    )


def _show_full_feedback(parent: tk.Misc, row: dict[str, str]) -> None:
    window = tk.Toplevel(parent)
    window.title("Detailed response feedback")
    window.geometry("820x680")
    window.minsize(650, 520)
    window.configure(bg=BG)

    tk.Label(
        window,
        text="Detailed response feedback",
        bg=BG,
        fg=TEXT,
        font=("Segoe UI", 18, "bold"),
    ).pack(anchor="w", padx=22, pady=(18, 10))

    text = tk.Text(
        window,
        wrap="word",
        bg=SURFACE,
        fg=TEXT,
        font=("Segoe UI", 11),
        relief="flat",
        padx=18,
        pady=16,
    )
    scrollbar = ttk.Scrollbar(window, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y", padx=(0, 18), pady=(0, 18))
    text.pack(fill="both", expand=True, padx=(18, 0), pady=(0, 18))

    sections = (
        ("Question", row.get("question", "")),
        ("Transcript", row.get("transcript", "")),
        ("Assessment summary", row.get("feedback", "")),
        ("Suggested response", row.get("proofread version", "")),
        ("Grammar", row.get("grammar", "")),
        ("Fluency & coherence", row.get("fluency & coherence", "")),
        ("Lexical resource", row.get("lexical resource (vocabulary)", "")),
        ("Pronunciation", row.get("pronunciation", "")),
    )
    text.tag_configure("heading", font=("Segoe UI", 11, "bold"), foreground=BLUE_DARK)
    for title, value in sections:
        text.insert("end", f"{title}\n", "heading")
        text.insert("end", f"{value or '[Not available]'}\n\n")
    text.configure(state="disabled")


def _cell(
    parent: tk.Misc,
    *,
    row: int,
    column: int,
    width: int,
    height: int,
    bg: str,
) -> tk.Frame:
    frame = tk.Frame(
        parent,
        width=width,
        height=height,
        bg=bg,
        highlightbackground=BORDER,
        highlightthickness=1,
        bd=0,
    )
    frame.grid(row=row, column=column, sticky="nsew")
    frame.grid_propagate(False)
    return frame


def _build_table(
    parent: tk.Misc,
    rows: list[dict[str, str]],
    detailed_rows: list[dict[str, str]],
    *,
    detailed: bool,
) -> None:
    columns = LONG_COLUMNS if detailed else SHORT_COLUMNS
    widths = {
        "question": 230,
        "voice record": 260,
        "transcript": 330,
        "feedback": 400,
        "proofread version": 480,
        "grammar": 330,
        "fluency & coherence": 330,
        "lexical resource (vocabulary)": 330,
        "pronunciation": 330,
    }

    canvas = tk.Canvas(parent, bg=SURFACE, highlightthickness=0)
    vertical = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    horizontal = ttk.Scrollbar(parent, orient="horizontal", command=canvas.xview)
    canvas.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
    vertical.pack(side="right", fill="y")
    horizontal.pack(side="bottom", fill="x")
    canvas.pack(side="left", fill="both", expand=True)

    table = tk.Frame(canvas, bg=SURFACE)
    table_width = sum(widths[column_name] for column_name in columns)
    table_window = canvas.create_window(
        (0, 0), window=table, anchor="nw", width=table_width
    )

    for column_index, column_name in enumerate(columns):
        table.grid_columnconfigure(
            column_index,
            minsize=widths[column_name],
            weight=0,
        )

    def update_scrollregion(_event=None) -> None:
        content_width = max(table_width, table.winfo_reqwidth())
        canvas.itemconfigure(table_window, width=content_width)
        canvas.configure(
            scrollregion=(
                0,
                0,
                content_width,
                max(table.winfo_reqheight(), canvas.winfo_height()),
            )
        )

    def scroll_horizontally(event) -> str:
        direction = -1 if event.delta > 0 else 1
        canvas.xview_scroll(direction, "units")
        return "break"

    def enable_horizontal_wheel(_event=None) -> None:
        canvas.bind_all("<Shift-MouseWheel>", scroll_horizontally)

    def disable_horizontal_wheel(_event=None) -> None:
        canvas.unbind_all("<Shift-MouseWheel>")

    table.bind("<Configure>", update_scrollregion)
    canvas.bind("<Configure>", update_scrollregion)
    canvas.bind("<Enter>", enable_horizontal_wheel)
    canvas.bind("<Leave>", disable_horizontal_wheel)

    for column_index, column_name in enumerate(columns):
        width = widths[column_name]
        header = _cell(
            table,
            row=0,
            column=column_index,
            width=width,
            height=46,
            bg=HEADER_BG,
        )
        tk.Label(
            header,
            text=column_name.title(),
            bg=HEADER_BG,
            fg=TEXT,
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="both", expand=True, padx=10, pady=8)

    for row_index, row_data in enumerate(rows, start=1):
        row_bg = SURFACE if row_index % 2 else "#fafbfc"
        row_height = 178
        for column_index, column_name in enumerate(columns):
            width = widths[column_name]
            cell = _cell(
                table,
                row=row_index,
                column=column_index,
                width=width,
                height=row_height,
                bg=row_bg,
            )
            value = row_data.get(column_name, "")

            if column_name == "voice record":
                AudioTimelinePlayer(cell, value, bg=row_bg).pack(
                    fill="x", padx=10, pady=(10, 8)
                )
                continue

            tk.Label(
                cell,
                text=value or "[Not available]",
                bg=row_bg,
                fg=TEXT,
                font=("Segoe UI", 9, "bold" if column_name == "question" else "normal"),
                wraplength=width - 20,
                justify="left",
                anchor="nw",
            ).pack(fill="both", expand=True, padx=10, pady=(10, 4))

    canvas.after_idle(update_scrollregion)


def show_speaking_results(
    root: tk.Misc,
    result_or_answers: dict[str, Any] | list[dict[str, Any]],
    reports: dict[str, str | Path] | None = None,
    on_close: Callable[[], None] | None = None,
) -> tk.Toplevel:
    reports = reports or {}
    if isinstance(result_or_answers, list):
        answers = result_or_answers
    else:
        answers = result_or_answers.get("answers") or []

    output_folder = Path(reports.get("output_folder") or Path.cwd())
    summary_rows, detailed_rows = build_feedback_rows(answers, output_folder)

    window = tk.Toplevel(root)
    window.title("Speaking test results")
    window.geometry("1500x860")
    window.minsize(1050, 680)
    window.configure(bg=BG)

    selected_view = tk.StringVar(value="summary")
    table_host = tk.Frame(window, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
    toggle_buttons: dict[str, tk.Button] = {}

    def close() -> None:
        stop_audio_playback()
        try:
            window.destroy()
        finally:
            if on_close:
                on_close()
            try:
                root.deiconify()
                root.lift()
                root.focus_force()
            except tk.TclError:
                pass

    def render_table() -> None:
        for child in table_host.winfo_children():
            child.destroy()
        detailed = selected_view.get() == "detailed"
        rows = detailed_rows if detailed else summary_rows
        _build_table(table_host, rows, detailed_rows, detailed=detailed)
        for key, button in toggle_buttons.items():
            active = key == selected_view.get()
            button.config(
                bg=BLUE if active else SURFACE,
                fg="white" if active else TEXT,
                activebackground=BLUE_DARK if active else "#e8edf3",
                activeforeground="white" if active else TEXT,
            )

    def select_view(view: str) -> None:
        selected_view.set(view)
        render_table()

    header = tk.Frame(window, bg=BG)
    header.pack(fill="x", padx=20, pady=(18, 10))
    title_stack = tk.Frame(header, bg=BG)
    title_stack.pack(side="left", anchor="nw")
    tk.Label(
        title_stack,
        text="Speaking test results",
        bg=BG,
        fg=TEXT,
        font=("Segoe UI", 21, "bold"),
    ).pack(anchor="w")
    view_actions = tk.Frame(header, bg=BG)
    view_actions.pack(side="right", anchor="se")
    return_button = _action_button(
        view_actions,
        "Return to main app",
        close,
        primary=True,
    )
    return_button.pack(side="left", padx=(0, 7))
    for key, label in (
        ("summary", "Assessment summary"),
        ("detailed", "Detailed assessment"),
    ):
        button = _action_button(view_actions, label, lambda value=key: select_view(value))
        button.pack(side="left", padx=(7, 0))
        toggle_buttons[key] = button

    table_host.pack(fill="both", expand=True, padx=20, pady=(0, 18))
    render_table()

    window.protocol("WM_DELETE_WINDOW", close)
    return window
