from __future__ import annotations

import argparse
import os
import webbrowser
from pathlib import Path
from typing import Any, Callable

import tkinter as tk
from tkinter import messagebox, ttk

from speaking_feedback_table import (
    answer_rows,
    display_headers,
    export_feedback_text_file,
    normalize_table_mode,
    parse_feedback_text,
    sorted_answer_entries,
    table_headers,
)

try:
    import winsound
except ImportError:  # pragma: no cover - Windows-only playback helper
    winsound = None


BG = "#f6f7f9"
SURFACE = "#ffffff"
BORDER = "#d8dee8"
TEXT = "#172033"
MUTED = "#526071"
HEADER = "#edf2f7"
PRIMARY = "#2457c5"
PRIMARY_DARK = "#1d47a2"
SOFT_BLUE = "#eaf2ff"
SOFT_GRAY = "#f0f4f8"


SHORT_COLUMN_CONFIG = {
    "question": (26, 210),
    "voice record": (26, 230),
    "transcript": (34, 285),
    "feedback": (40, 360),
    "proofread version": (34, 285),
}

LONG_COLUMN_CONFIG = {
    "question": (24, 200),
    "voice record": (25, 220),
    "transcript": (30, 260),
    "feedback": (34, 300),
    "proofread version": (30, 260),
    "grammar": (30, 270),
    "fluency & coherence": (34, 300),
    "lexical resource (vocabulary)": (34, 300),
    "pronunciation": (30, 270),
}


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _shorten(value: str, limit: int = 650) -> str:
    value = " ".join(_as_text(value).split())
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _feedback_text_from_entry(entry: dict[str, Any]) -> str:
    return _as_text(entry.get("feedback_raw") or entry.get("feedback") or entry.get("feedback_text"))


def _report_path(report_paths: dict[str, Any] | None, key: str) -> Path | None:
    if not report_paths:
        return None
    value = report_paths.get(key)
    if not value:
        return None
    return Path(value)


def _mode_report_path(report_paths: dict[str, Any] | None, mode: str, short_key: str, long_key: str) -> Path | None:
    preferred_key = long_key if normalize_table_mode(mode) == "long" else short_key
    preferred_path = _report_path(report_paths, preferred_key)
    if preferred_path is not None and preferred_path.exists():
        return preferred_path
    return _report_path(report_paths, short_key)


def _report_folder(report_paths: dict[str, Any] | None) -> Path | None:
    for key in ("feedback_txt", "feedback_html", "feedback_csv", "feedback_long_html", "feedback_long_csv"):
        path = _report_path(report_paths, key)
        if path is not None:
            return path.parent
    return None


def _open_path(path: Path | None) -> None:
    if path is None:
        messagebox.showinfo("Report unavailable", "This report was not created yet.")
        return
    if not path.exists():
        messagebox.showerror("File not found", str(path))
        return
    try:
        if hasattr(os, "startfile"):
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            webbrowser.open(path.resolve().as_uri())
    except OSError as exc:
        messagebox.showerror("Could not open file", str(exc))


def _play_audio(path_text: str) -> None:
    path = Path(path_text)
    if not path.exists():
        messagebox.showerror("Audio not found", str(path))
        return

    if winsound is not None and path.suffix.lower() == ".wav":
        try:
            winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            return
        except RuntimeError as exc:
            messagebox.showerror("Could not play audio", str(exc))
            return

    _open_path(path)


def _stop_audio() -> None:
    if winsound is not None:
        try:
            winsound.PlaySound(None, getattr(winsound, "SND_PURGE", 0))
            return
        except RuntimeError as exc:
            messagebox.showerror("Could not stop audio", str(exc))
            return
    messagebox.showinfo("Stop audio", "Audio was opened in your system player. Stop it there.")


def _build_audio_player_cell(parent: tk.Misc, path_text: str, *, wraplength: int) -> tk.Frame:
    audio_cell = tk.Frame(parent, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
    path = Path(path_text) if path_text else None
    has_audio = bool(path_text and path is not None and path.exists())
    audio_name = path.name if path is not None and path.name else "[No audio]"

    controls = tk.Frame(audio_cell, bg=SOFT_GRAY, padx=10, pady=8)
    controls.pack(fill="x", padx=8, pady=(8, 8))

    button_state = "normal" if path_text else "disabled"
    tk.Button(
        controls,
        text="▶",
        command=lambda p=path_text: _play_audio(p),
        state=button_state,
        bg=SOFT_GRAY,
        fg=TEXT,
        activebackground="#e1e7ef",
        relief="flat",
        bd=0,
        padx=8,
        pady=2,
    ).pack(side="left")
    tk.Button(
        controls,
        text="■",
        command=_stop_audio,
        state=button_state,
        bg=SOFT_GRAY,
        fg=TEXT,
        activebackground="#e1e7ef",
        relief="flat",
        bd=0,
        padx=8,
        pady=2,
    ).pack(side="left", padx=(4, 8))
    tk.Label(
        controls,
        text="🔊",
        bg=SOFT_GRAY,
        fg=MUTED if has_audio else "#9aa5b1",
        font=("Segoe UI", 12),
        padx=4,
    ).pack(side="left")
    tk.Label(
        controls,
        text="⋮",
        bg=SOFT_GRAY,
        fg=MUTED,
        font=("Segoe UI", 14, "bold"),
        padx=8,
    ).pack(side="right")

    tk.Label(
        audio_cell,
        text=audio_name,
        bg=SURFACE,
        fg=TEXT,
        wraplength=wraplength,
        justify="left",
        anchor="nw",
        font=("Segoe UI", 9, "bold"),
        padx=8,
        pady=0,
    ).pack(fill="x", pady=(4, 0))

    path_label = path_text if path_text else "Audio file was not recorded."
    tk.Label(
        audio_cell,
        text=path_label,
        bg=SURFACE,
        fg=MUTED if path_text else "#9aa5b1",
        wraplength=wraplength,
        justify="left",
        anchor="nw",
        font=("Segoe UI", 8),
        padx=8,
        pady=0,
    ).pack(fill="x", pady=(4, 8))

    return audio_cell


def _show_text_detail(parent: tk.Misc, title: str, body: str) -> None:
    window = tk.Toplevel(parent)
    window.title(title)
    window.geometry("760x540")
    window.configure(bg=BG)

    frame = tk.Frame(window, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
    frame.pack(fill="both", expand=True, padx=16, pady=16)

    text = tk.Text(
        frame,
        wrap="word",
        bg=SURFACE,
        fg=TEXT,
        relief="flat",
        font=("Segoe UI", 10),
        padx=12,
        pady=12,
    )
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)

    text.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    text.insert("1.0", body or "[No content]")
    text.configure(state="disabled")


def _clear_root(root: tk.Misc) -> None:
    for child in list(root.winfo_children()):
        child.destroy()


def _clear_frame(frame: tk.Misc) -> None:
    for child in list(frame.winfo_children()):
        child.destroy()


def _cell_label(parent: tk.Misc, text: str, *, wraplength: int, width: int, bold: bool = False) -> tk.Label:
    return tk.Label(
        parent,
        text=text,
        bg=SURFACE,
        fg=TEXT,
        justify="left",
        anchor="nw",
        wraplength=wraplength,
        width=width,
        font=("Segoe UI", 9, "bold" if bold else "normal"),
        padx=8,
        pady=8,
        highlightbackground=BORDER,
        highlightthickness=1,
    )


def _mode_button(parent: tk.Misc, text: str, selected: bool, command: Callable[[], None]) -> tk.Button:
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=PRIMARY if selected else "#ffffff",
        fg="#ffffff" if selected else TEXT,
        activebackground=PRIMARY_DARK if selected else SOFT_GRAY,
        activeforeground="#ffffff" if selected else TEXT,
        relief="flat" if selected else "solid",
        bd=0 if selected else 1,
        padx=12,
        pady=6,
    )


def show_speaking_results(
    root: tk.Tk | tk.Toplevel,
    entries: list[dict[str, Any]],
    report_paths: dict[str, Any] | None = None,
    *,
    on_close: Callable[[], None] | None = None,
    table_mode: str | None = "short",
) -> None:
    """Render the speaking result table in the supplied Tk window."""
    ordered_entries = sorted_answer_entries(entries)
    _clear_root(root)

    current_mode = tk.StringVar(root, value=normalize_table_mode(table_mode))
    min_table_width = {"value": 1120}

    root.title("IELTS Speaking Results")
    root.configure(bg=BG)
    try:
        root.geometry("1180x760")
        root.minsize(960, 620)
    except tk.TclError:
        pass

    txt_path = _report_path(report_paths, "feedback_txt")

    def finish() -> None:
        if on_close is not None:
            on_close()
        else:
            root.destroy()

    try:
        root.protocol("WM_DELETE_WINDOW", finish)
    except tk.TclError:
        pass

    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=18, pady=(16, 10))

    title = tk.Label(
        header,
        text="Speaking Test Results",
        bg=BG,
        fg=TEXT,
        font=("Segoe UI", 20, "bold"),
        anchor="w",
    )
    title.pack(side="left", fill="x", expand=True)

    button_bar = tk.Frame(header, bg=BG)
    button_bar.pack(side="right")

    def open_html() -> None:
        _open_path(_mode_report_path(report_paths, current_mode.get(), "feedback_html", "feedback_long_html"))

    def open_csv() -> None:
        _open_path(_mode_report_path(report_paths, current_mode.get(), "feedback_csv", "feedback_long_csv"))

    for label_text, callback in (
        ("Open HTML", open_html),
        ("Open CSV", open_csv),
        ("Open Text", lambda: _open_path(txt_path)),
        ("Open Folder", lambda: _open_path(_report_folder(report_paths))),
    ):
        tk.Button(
            button_bar,
            text=label_text,
            command=callback,
            bg="#ffffff",
            fg=TEXT,
            relief="solid",
            bd=1,
            padx=12,
            pady=6,
        ).pack(side="left", padx=(0, 8))

    tk.Button(
        button_bar,
        text="Close / Finish",
        command=finish,
        bg=PRIMARY,
        fg="#ffffff",
        activebackground=PRIMARY_DARK,
        relief="flat",
        padx=14,
        pady=7,
    ).pack(side="left")

    subheader = tk.Frame(root, bg=BG)
    subheader.pack(fill="x", padx=20, pady=(0, 10))

    count = tk.Label(
        subheader,
        text=f"{len(ordered_entries)} answers processed",
        bg=BG,
        fg=MUTED,
        font=("Segoe UI", 10),
        anchor="w",
    )
    count.pack(side="left", fill="x", expand=True)

    mode_bar = tk.Frame(subheader, bg=BG)
    mode_bar.pack(side="right")

    shell = tk.Frame(root, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
    shell.pack(fill="both", expand=True, padx=18, pady=(0, 18))

    canvas = tk.Canvas(shell, bg=SURFACE, highlightthickness=0)
    v_scroll = ttk.Scrollbar(shell, orient="vertical", command=canvas.yview)
    h_scroll = ttk.Scrollbar(shell, orient="horizontal", command=canvas.xview)
    table = tk.Frame(canvas, bg=SURFACE)

    canvas.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
    canvas_window = canvas.create_window((0, 0), window=table, anchor="nw")

    canvas.grid(row=0, column=0, sticky="nsew")
    v_scroll.grid(row=0, column=1, sticky="ns")
    h_scroll.grid(row=1, column=0, sticky="ew")
    shell.grid_rowconfigure(0, weight=1)
    shell.grid_columnconfigure(0, weight=1)

    def update_scroll_region(_event: tk.Event | None = None) -> None:
        canvas.configure(scrollregion=canvas.bbox("all"))

    def update_canvas_width(event: tk.Event | None = None) -> None:
        width = canvas.winfo_width() if event is None else event.width
        canvas.itemconfigure(canvas_window, width=max(width, min_table_width["value"]))

    table.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", update_canvas_width)

    def set_mode(mode: str) -> None:
        current_mode.set(normalize_table_mode(mode))
        render_mode_buttons()
        render_table()

    def render_mode_buttons() -> None:
        _clear_frame(mode_bar)
        selected_mode = current_mode.get()
        _mode_button(
            mode_bar,
            "Short Table",
            selected_mode == "short",
            lambda: set_mode("short"),
        ).pack(side="left", padx=(0, 6))
        _mode_button(
            mode_bar,
            "Long Table",
            selected_mode == "long",
            lambda: set_mode("long"),
        ).pack(side="left")

    def render_table() -> None:
        _clear_frame(table)
        mode = current_mode.get()
        rows = answer_rows(ordered_entries, table_mode=mode)
        keys = table_headers(mode)
        labels = display_headers(mode)
        config = LONG_COLUMN_CONFIG if mode == "long" else SHORT_COLUMN_CONFIG
        min_table_width["value"] = 2100 if mode == "long" else 1120

        for col, (key, heading) in enumerate(zip(keys, labels, strict=False)):
            width, _wrap = config[key]
            label = tk.Label(
                table,
                text=heading,
                bg=HEADER,
                fg=TEXT,
                font=("Segoe UI", 9, "bold"),
                anchor="w",
                padx=8,
                pady=8,
                width=width,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            label.grid(row=0, column=col, sticky="nsew")
            table.grid_columnconfigure(col, weight=1)

        if not rows:
            empty = tk.Label(
                table,
                text="No answer rows were found in this report.",
                bg=SURFACE,
                fg=MUTED,
                font=("Segoe UI", 11),
                anchor="w",
                padx=12,
                pady=18,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            empty.grid(row=1, column=0, columnspan=len(keys), sticky="ew")

        for row_index, (entry, row_data) in enumerate(zip(ordered_entries, rows, strict=False), start=1):
            raw_feedback = _feedback_text_from_entry(entry)
            question = row_data.get("question", "")
            wav_path = row_data.get("voice record", "")

            for col, key in enumerate(keys):
                width, wrap = config[key]
                value = row_data.get(key, "")

                if key == "question":
                    _cell_label(table, value, wraplength=wrap, width=width, bold=True).grid(
                        row=row_index, column=col, sticky="nsew"
                    )
                    continue

                if key == "voice record":
                    _build_audio_player_cell(table, wav_path, wraplength=wrap).grid(
                        row=row_index, column=col, sticky="nsew"
                    )
                    continue

                if key == "feedback":
                    feedback_cell = tk.Frame(table, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
                    feedback_cell.grid(row=row_index, column=col, sticky="nsew")
                    tk.Label(
                        feedback_cell,
                        text=_shorten(value),
                        bg=SURFACE,
                        fg=TEXT,
                        wraplength=wrap,
                        justify="left",
                        anchor="nw",
                        font=("Segoe UI", 9),
                        padx=8,
                        pady=8,
                    ).pack(fill="both", expand=True)
                    tk.Button(
                        feedback_cell,
                        text="View full feedback",
                        command=lambda q=question, f=raw_feedback: _show_text_detail(
                            root, f"Feedback - {q[:60]}", f
                        ),
                        bg="#ffffff",
                        fg=TEXT,
                        relief="solid",
                        bd=1,
                        padx=8,
                        pady=3,
                    ).pack(anchor="w", padx=8, pady=(0, 8))
                    continue

                if key == "proofread version":
                    display_value = value or "[Proofread version unavailable]"
                else:
                    display_value = value or "[Not found]"
                _cell_label(table, display_value, wraplength=wrap, width=width).grid(
                    row=row_index, column=col, sticky="nsew"
                )

        update_scroll_region()
        update_canvas_width()

    render_mode_buttons()
    render_table()


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview a speaking feedback table in Tkinter.")
    parser.add_argument("feedback_txt", help="Path to an existing speaking feedback .txt file.")
    parser.add_argument(
        "--output-dir",
        default="answers",
        help="Folder used to write source-specific preview table files.",
    )
    parser.add_argument(
        "--table-mode",
        choices=("short", "long"),
        default="short",
        help="Initial table mode to display.",
    )
    args = parser.parse_args()

    source = Path(args.feedback_txt)
    entries, _final_report = parse_feedback_text(source.read_text(encoding="utf-8", errors="replace"))
    if not entries:
        parser.exit(1, f"Error: no ANSWER blocks found in {source}\n")

    report_paths = export_feedback_text_file(
        source,
        args.output_dir,
        missing_proofread_text="[Not in source feedback file]",
    )

    root = tk.Tk()
    show_speaking_results(root, entries, report_paths, table_mode=args.table_mode)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
