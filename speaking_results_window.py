from __future__ import annotations

import argparse
import os
import webbrowser
from pathlib import Path
from typing import Any, Callable

import tkinter as tk
from tkinter import messagebox, ttk

from speaking_feedback_table import export_feedback_text_file, parse_feedback_text, sorted_answer_entries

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


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _shorten(value: str, limit: int = 650) -> str:
    value = " ".join(_as_text(value).split())
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _report_path(report_paths: dict[str, Any] | None, key: str) -> Path | None:
    if not report_paths:
        return None
    value = report_paths.get(key)
    if not value:
        return None
    return Path(value)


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


def show_speaking_results(
    root: tk.Tk | tk.Toplevel,
    entries: list[dict[str, Any]],
    report_paths: dict[str, Any] | None = None,
    *,
    on_close: Callable[[], None] | None = None,
) -> None:
    """Render the speaking result table in the supplied Tk window."""
    ordered_entries = sorted_answer_entries(entries)
    _clear_root(root)

    root.title("IELTS Speaking Results")
    root.configure(bg=BG)
    try:
        root.geometry("1180x760")
        root.minsize(960, 620)
    except tk.TclError:
        pass

    html_path = _report_path(report_paths, "feedback_html")
    csv_path = _report_path(report_paths, "feedback_csv")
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

    for label_text, path in (
        ("Open HTML", html_path),
        ("Open CSV", csv_path),
        ("Open Text", txt_path),
    ):
        tk.Button(
            button_bar,
            text=label_text,
            command=lambda p=path: _open_path(p),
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
        activebackground="#1d47a2",
        relief="flat",
        padx=14,
        pady=7,
    ).pack(side="left")

    count = tk.Label(
        root,
        text=f"{len(ordered_entries)} answers processed",
        bg=BG,
        fg=MUTED,
        font=("Segoe UI", 10),
        anchor="w",
    )
    count.pack(fill="x", padx=20, pady=(0, 10))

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

    def update_canvas_width(event: tk.Event) -> None:
        canvas.itemconfigure(canvas_window, width=max(event.width, 1120))

    table.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", update_canvas_width)

    headers = [
        ("Question", 26, 210),
        ("Voice record", 22, 170),
        ("Transcript", 34, 285),
        ("Feedback", 40, 360),
        ("Proofread version", 34, 285),
    ]

    for col, (heading, width, wrap) in enumerate(headers):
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

    for row_index, entry in enumerate(ordered_entries, start=1):
        question = _as_text(entry.get("question"))
        wav_path = _as_text(entry.get("wav_path") or entry.get("audio"))
        transcript = _as_text(entry.get("transcript"))
        feedback = _as_text(entry.get("feedback_raw") or entry.get("feedback"))
        proofread = _as_text(entry.get("proofread_text") or entry.get("proofread_version"))

        _cell_label(table, question, wraplength=210, width=26, bold=True).grid(
            row=row_index, column=0, sticky="nsew"
        )

        audio_cell = tk.Frame(table, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        audio_cell.grid(row=row_index, column=1, sticky="nsew")
        audio_name = Path(wav_path).name if wav_path else "[No audio]"
        tk.Label(
            audio_cell,
            text=audio_name,
            bg=SURFACE,
            fg=TEXT,
            wraplength=160,
            justify="left",
            anchor="nw",
            font=("Segoe UI", 9),
            padx=8,
            pady=8,
        ).pack(fill="x")
        tk.Button(
            audio_cell,
            text="Play",
            command=lambda p=wav_path: _play_audio(p),
            bg="#ffffff",
            fg=TEXT,
            relief="solid",
            bd=1,
            padx=8,
            pady=3,
        ).pack(anchor="w", padx=8, pady=(0, 8))

        _cell_label(table, transcript, wraplength=285, width=34).grid(
            row=row_index, column=2, sticky="nsew"
        )

        feedback_cell = tk.Frame(table, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1)
        feedback_cell.grid(row=row_index, column=3, sticky="nsew")
        tk.Label(
            feedback_cell,
            text=_shorten(feedback),
            bg=SURFACE,
            fg=TEXT,
            wraplength=360,
            justify="left",
            anchor="nw",
            font=("Segoe UI", 9),
            padx=8,
            pady=8,
        ).pack(fill="both", expand=True)
        tk.Button(
            feedback_cell,
            text="View",
            command=lambda q=question, f=feedback: _show_text_detail(
                root, f"Feedback - {q[:60]}", f
            ),
            bg="#ffffff",
            fg=TEXT,
            relief="solid",
            bd=1,
            padx=8,
            pady=3,
        ).pack(anchor="w", padx=8, pady=(0, 8))

        _cell_label(
            table,
            proofread or "[Proofread version unavailable]",
            wraplength=285,
            width=34,
        ).grid(row=row_index, column=4, sticky="nsew")


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview a speaking feedback table in Tkinter.")
    parser.add_argument("feedback_txt", help="Path to an existing speaking feedback .txt file.")
    parser.add_argument(
        "--output-dir",
        default="answers",
        help="Folder used to write source-specific preview table files.",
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
    show_speaking_results(root, entries, report_paths)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
