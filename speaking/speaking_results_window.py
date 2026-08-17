from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any, Callable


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
    path = Path(audio_path)
    if not path.exists():
        messagebox.showwarning("Final feedback audio", f"Audio file not found:\n{path}")
        return

    def worker() -> None:
        try:
            import sounddevice as sd
            import soundfile as sf

            data, sample_rate = sf.read(path, dtype="float32")
            sd.play(data, sample_rate)
            sd.wait()
        except Exception as exc:
            try:
                _open_path(path)
            except Exception:
                messagebox.showerror("Audio playback", str(exc))

    threading.Thread(target=worker, daemon=True).start()


def _criterion_text(result: dict[str, Any], key: str) -> str:
    criterion = (result.get("bands") or {}).get(key) or {}
    band = criterion.get("band", "—")
    advice = criterion.get("advice", "")
    evidence = criterion.get("evidence") or []
    lines = [f"Band: {band}"]
    if evidence:
        lines.append("Evidence:")
        lines.extend(f"• {item}" for item in evidence)
    if advice:
        lines.extend(["", "Advice:", str(advice)])
    return "\n".join(lines)


def show_speaking_results(
    root: tk.Misc,
    result_or_answers: dict[str, Any] | list[dict[str, Any]],
    reports: dict[str, str] | None = None,
    on_close: Callable[[], None] | None = None,
) -> tk.Toplevel:
    """Show final IELTS bands and per-answer feedback.

    The first argument after ``root`` may be the new server result dictionary or
    the old ``answers_log`` list.  Supporting both shapes prevents the rewritten
    package from breaking older launchers while users migrate.
    """

    reports = reports or {}
    if isinstance(result_or_answers, list):
        result: dict[str, Any] = {
            "answers": result_or_answers,
            "bands": {},
            "overall_band": "—",
            "overall_short_summary": "",
            "overall_long_report": "",
        }
    else:
        result = result_or_answers

    window = tk.Toplevel(root)
    window.title("IELTS Speaking Results")
    window.geometry("1220x790")
    window.minsize(980, 680)
    window.configure(bg="#071024")

    style = ttk.Style(window)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", background="#101a36", fieldbackground="#101a36", foreground="#edf4ff", rowheight=30)
    style.configure("Treeview.Heading", background="#1b2a54", foreground="#8ef1e6", font=("Segoe UI", 10, "bold"))
    style.map("Treeview", background=[("selected", "#3258c9")])
    style.configure("TNotebook", background="#071024", borderwidth=0)
    style.configure("TNotebook.Tab", background="#17234a", foreground="#edf4ff", padding=(16, 9))
    style.map("TNotebook.Tab", background=[("selected", "#3157c8")])

    header = tk.Frame(window, bg="#0b1530", height=112)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="IELTS Speaking Assessment",
        font=("Segoe UI", 24, "bold"),
        fg="#f3f7ff",
        bg="#0b1530",
    ).pack(side="left", padx=28, pady=24)

    overall = result.get("overall_band", "—")
    overall_card = tk.Frame(header, bg="#13255d", highlightbackground="#4774ff", highlightthickness=1)
    overall_card.pack(side="right", padx=28, pady=16)
    tk.Label(overall_card, text="Overall Band", font=("Segoe UI", 11), fg="#9eb1d9", bg="#13255d").pack(padx=28, pady=(11, 0))
    tk.Label(overall_card, text=str(overall), font=("Segoe UI", 28, "bold"), fg="#61e7d9", bg="#13255d").pack(padx=28, pady=(0, 10))

    criteria_frame = tk.Frame(window, bg="#071024")
    criteria_frame.pack(fill="x", padx=24, pady=(18, 10))
    criteria = [
        ("fluency_coherence", "Fluency & Coherence"),
        ("lexical_resource", "Lexical Resource"),
        ("grammar", "Grammar Range & Accuracy"),
        ("pronunciation", "Pronunciation"),
    ]
    bands = result.get("bands") or {}
    for idx, (key, title) in enumerate(criteria):
        card = tk.Frame(criteria_frame, bg="#101a36", highlightbackground="#223665", highlightthickness=1)
        card.grid(row=0, column=idx, sticky="nsew", padx=6)
        criteria_frame.grid_columnconfigure(idx, weight=1)
        tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), fg="#b9c8ec", bg="#101a36", wraplength=220).pack(padx=10, pady=(12, 3))
        tk.Label(card, text=str((bands.get(key) or {}).get("band", "—")), font=("Segoe UI", 22, "bold"), fg="#83efe3", bg="#101a36").pack(pady=(0, 10))

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=24, pady=10)

    summary_tab = tk.Frame(notebook, bg="#071024")
    answers_tab = tk.Frame(notebook, bg="#071024")
    skills_tab = tk.Frame(notebook, bg="#071024")
    notebook.add(summary_tab, text="Summary")
    notebook.add(answers_tab, text="Per-answer feedback")
    notebook.add(skills_tab, text="Criterion detail")

    summary_text = tk.Text(summary_tab, wrap="word", font=("Segoe UI", 11), bg="#101a36", fg="#edf4ff", insertbackground="white", relief="flat", padx=18, pady=16)
    summary_scroll = ttk.Scrollbar(summary_tab, orient="vertical", command=summary_text.yview)
    summary_text.configure(yscrollcommand=summary_scroll.set)
    summary_scroll.pack(side="right", fill="y")
    summary_text.pack(side="left", fill="both", expand=True)
    summary_content = result.get("overall_long_report") or result.get("overall_short_summary") or "No overall summary was returned."
    summary_text.insert("1.0", str(summary_content))
    summary_text.configure(state="disabled")

    columns = ("answer", "part", "question", "transcript", "short feedback")
    tree = ttk.Treeview(answers_tab, columns=columns, show="headings")
    widths = {"answer": 65, "part": 75, "question": 280, "transcript": 350, "short feedback": 400}
    for column in columns:
        tree.heading(column, text=column.title())
        tree.column(column, width=widths[column], minwidth=55, stretch=True)
    yscroll = ttk.Scrollbar(answers_tab, orient="vertical", command=tree.yview)
    xscroll = ttk.Scrollbar(answers_tab, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
    yscroll.pack(side="right", fill="y")
    xscroll.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)

    answers = result.get("answers") or []
    for item in sorted(answers, key=lambda value: int(value.get("answer_index", 0))):
        feedback = item.get("feedback") or {}
        tree.insert(
            "",
            "end",
            values=(
                int(item.get("answer_index", 0)) + 1,
                item.get("part", ""),
                item.get("question", ""),
                item.get("transcript", ""),
                feedback.get("short_feedback", ""),
            ),
        )

    criterion_notebook = ttk.Notebook(skills_tab)
    criterion_notebook.pack(fill="both", expand=True)
    for key, title in criteria:
        frame = tk.Frame(criterion_notebook, bg="#071024")
        criterion_notebook.add(frame, text=title)
        text = tk.Text(frame, wrap="word", font=("Segoe UI", 11), bg="#101a36", fg="#edf4ff", relief="flat", padx=16, pady=14)
        text.pack(fill="both", expand=True)
        text.insert("1.0", _criterion_text(result, key))
        text.configure(state="disabled")

    controls = tk.Frame(window, bg="#071024")
    controls.pack(fill="x", padx=24, pady=(4, 20))

    final_audio = reports.get("final_audio") or result.get("final_audio_path") or ""
    if final_audio:
        tk.Button(
            controls,
            text="▶ Play final spoken feedback",
            command=lambda: play_feedback_audio(final_audio),
            bg="#3157c8",
            fg="white",
            activebackground="#426ee9",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=16,
            pady=9,
        ).pack(side="left")

    word_report = reports.get("word_report")
    if word_report:
        tk.Button(
            controls,
            text="W  Open Word report",
            command=lambda: _open_path(word_report),
            bg="#214eb5",
            fg="white",
            activebackground="#315fd0",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=9,
        ).pack(side="left", padx=(10, 0))

    output_folder = reports.get("output_folder")
    if output_folder:
        tk.Button(
            controls,
            text="Open results folder",
            command=lambda: _open_path(output_folder),
            bg="#17234a",
            fg="white",
            activebackground="#23376a",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=9,
        ).pack(side="left", padx=(10, 0))

    def close() -> None:
        try:
            window.destroy()
        finally:
            if on_close:
                on_close()

    tk.Button(
        controls,
        text="Close",
        command=close,
        bg="#2a334e",
        fg="white",
        activebackground="#394463",
        activeforeground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        padx=18,
        pady=9,
    ).pack(side="right")
    window.protocol("WM_DELETE_WINDOW", close)
    return window
