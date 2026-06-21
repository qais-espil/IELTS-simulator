from __future__ import annotations

import math
import tkinter as tk


BG = "#050917"
HEADER_BG = "#070b1c"
PANEL_BG = "#0a1024"
BORDER = "#1a2442"
TEXT = "#eef4ff"
MUTED = "#9aa5c3"
BLUE = "#4f73ff"
CYAN = "#4fe6dd"
TEAL = "#54f0dd"


class SpeakingTestTheme:
    """Dark IELTS speaking test shell inspired by the supplied mockup."""

    def __init__(self, root: tk.Tk, on_next, total_questions: int):
        self.root = root
        self.on_next = on_next
        self.total_questions = max(1, int(total_questions))
        self.current_part = "Part 1"
        self.current_percent = 0
        self.question_base_percent = 0
        self.activity = "examiner"
        self.phase = 0.0

        self._build()
        self.set_stage("Examiner speaking", "Please listen...", "examiner")
        self.set_question("Part 1", "", 0)

    def widgets(self):
        return self.question_label, self.timer_label, self.wave_canvas, self.next_button, None

    def _build(self) -> None:
        self.root.title("IELTS Speaking Test")
        self.root.geometry("1280x760")
        self.root.minsize(1050, 650)
        self.root.configure(bg=BG)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass

        self.header = tk.Frame(self.root, bg=HEADER_BG, height=104)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        brand = tk.Frame(self.header, bg=HEADER_BG)
        brand.pack(side="left", padx=(30, 20), pady=20)

        icon = tk.Canvas(brand, width=54, height=54, bg=HEADER_BG, highlightthickness=0)
        icon.pack(side="left")
        icon.create_rectangle(4, 4, 50, 50, fill="#121b4b", outline="#1c2d70", width=1)
        icon.create_oval(16, 14, 40, 38, outline=CYAN, width=2)
        icon.create_line(22, 37, 14, 44, fill=CYAN, width=2)

        title_box = tk.Frame(brand, bg=HEADER_BG)
        title_box.pack(side="left", padx=(16, 0))
        tk.Label(
            title_box,
            text="IELTS Speaking Test",
            font=("Segoe UI", 18, "bold"),
            fg=TEXT,
            bg=HEADER_BG,
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="Practice Mode",
            font=("Segoe UI", 13),
            fg=MUTED,
            bg=HEADER_BG,
        ).pack(anchor="w", pady=(4, 0))

        self.part_canvas = tk.Canvas(self.header, width=520, height=86, bg=HEADER_BG, highlightthickness=0)
        self.part_canvas.pack(side="left", expand=True, pady=8)

        tools = tk.Frame(self.header, bg=HEADER_BG)
        tools.pack(side="right", padx=32, pady=22)
        self._icon_button(tools, "?", "Help").pack(side="right", padx=(12, 0))
        self._icon_button(tools, "*", "Settings").pack(side="right")

        separator = tk.Frame(self.root, bg=BORDER, height=1)
        separator.pack(fill="x")

        self.stage = tk.Frame(self.root, bg=BG)
        self.stage.pack(fill="both", expand=True)

        self.status_title = tk.Label(
            self.stage,
            text="Examiner speaking",
            font=("Segoe UI", 30, "bold"),
            fg=CYAN,
            bg=BG,
        )
        self.status_title.pack(pady=(72, 6))

        self.status_subtitle = tk.Label(
            self.stage,
            text="Please listen...",
            font=("Segoe UI", 16),
            fg=MUTED,
            bg=BG,
        )
        self.status_subtitle.pack()

        self.question_label = tk.Label(
            self.stage,
            text="",
            wraplength=940,
            justify="center",
            font=("Segoe UI", 13),
            fg="#c7d2fe",
            bg=BG,
        )
        self.question_label.pack(padx=48, pady=(18, 4))

        self.wave_canvas = tk.Canvas(self.stage, height=210, bg=BG, highlightthickness=0)
        self.wave_canvas.pack(fill="x", padx=72, pady=(4, 14))

        self.control_panel = tk.Frame(self.stage, bg=BG)
        self.control_panel.pack(pady=(0, 12))

        self.timer_label = tk.Label(
            self.control_panel,
            text="",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT,
            bg="#0c1430",
            padx=22,
            pady=10,
        )
        self.timer_label.pack(side="left", padx=(0, 12))

        self.next_button = tk.Button(
            self.control_panel,
            text="Skip / Next",
            font=("Segoe UI", 12, "bold"),
            bg=BLUE,
            fg="white",
            activebackground="#6786ff",
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=24,
            pady=10,
            command=self.on_next,
        )
        self.next_button.pack(side="left")

        self.footer = tk.Frame(self.root, bg=BG, height=116)
        self.footer.pack(fill="x", side="bottom", padx=28, pady=(0, 22))
        self.footer.pack_propagate(False)

        left = self._footer_card(self.footer, "Focus & speak naturally", "The test adapts automatically", "shield")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        middle = self._progress_card(self.footer)
        middle.pack(side="left", fill="both", expand=True, padx=12)

        right = self._footer_card(self.footer, "AI Examiner", "Ensuring a fair and accurate evaluation", "brain")
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self._draw_part_tracker()
        self._draw_progress()

    def _icon_button(self, parent: tk.Misc, text: str, name: str) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            width=3,
            height=1,
            font=("Segoe UI", 18, "bold"),
            bg="#10172f",
            fg="#cbd5e1",
            activebackground="#17203f",
            activeforeground=TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            takefocus=False,
            command=lambda: None,
        )

    def _footer_card(self, parent: tk.Misc, title: str, subtitle: str, icon_name: str) -> tk.Frame:
        card = tk.Frame(parent, bg=PANEL_BG, highlightbackground=BORDER, highlightthickness=1)
        inner = tk.Frame(card, bg=PANEL_BG)
        inner.pack(fill="both", expand=True, padx=28, pady=20)

        icon = tk.Canvas(inner, width=50, height=50, bg=PANEL_BG, highlightthickness=0)
        icon.pack(side="left", padx=(0, 16))
        icon.create_rectangle(3, 3, 47, 47, fill="#14205a", outline="#1d2d6e")
        if icon_name == "shield":
            icon.create_polygon(25, 12, 36, 17, 33, 34, 25, 39, 17, 34, 14, 17, fill="", outline="#7aa2ff", width=2)
            icon.create_line(20, 25, 24, 29, 31, 20, fill="#7aa2ff", width=2)
        else:
            icon.create_oval(14, 13, 25, 36, outline=CYAN, width=2)
            icon.create_oval(25, 13, 36, 36, outline=CYAN, width=2)
            icon.create_line(25, 15, 25, 36, fill=CYAN, width=2)

        text_box = tk.Frame(inner, bg=PANEL_BG)
        text_box.pack(side="left", fill="both", expand=True)
        tk.Label(text_box, text=title, font=("Segoe UI", 13, "bold"), fg=TEXT, bg=PANEL_BG).pack(anchor="w")
        tk.Label(text_box, text=subtitle, font=("Segoe UI", 11), fg=MUTED, bg=PANEL_BG).pack(anchor="w", pady=(6, 0))
        return card

    def _progress_card(self, parent: tk.Misc) -> tk.Frame:
        card = tk.Frame(parent, bg=BG)
        inner = tk.Frame(card, bg=BG)
        inner.pack(fill="both", expand=True, padx=16, pady=18)

        self.progress_value = tk.Label(
            inner,
            text="0%",
            font=("Segoe UI", 15, "bold"),
            fg=TEXT,
            bg=BG,
            width=4,
        )
        self.progress_value.pack(side="left", padx=(0, 18))

        text_box = tk.Frame(inner, bg=BG)
        text_box.pack(side="left", fill="both", expand=True)
        tk.Label(text_box, text="Test Progress", font=("Segoe UI", 13, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
        self.progress_canvas = tk.Canvas(text_box, height=18, bg=BG, highlightthickness=0)
        self.progress_canvas.pack(fill="x", pady=(12, 0))
        return card

    def set_stage(self, title: str, subtitle: str, activity: str = "examiner") -> None:
        self.activity = activity
        try:
            self.status_title.config(text=title, fg=CYAN if activity != "recording" else BLUE)
            self.status_subtitle.config(text=subtitle)
        except tk.TclError:
            pass

    def set_question(self, part: str, question: str, answer_index: int | None = None) -> None:
        self.current_part = part
        if answer_index is not None:
            self.question_base_percent = min(100, max(0, int((answer_index / self.total_questions) * 100)))
            self.current_percent = self.question_base_percent
        display = question.strip()
        try:
            self.question_label.config(text=display)
        except tk.TclError:
            pass
        self._draw_part_tracker()
        self._draw_progress()

    def update_timer(self, mode: str, remaining: int, total_seconds: int) -> None:
        mode_lower = mode.lower()
        if mode_lower.startswith("preparation"):
            self.set_stage("Preparation time", "Make brief notes before you speak.", "preparation")
        elif mode_lower.startswith("speaking"):
            self.set_stage("Your turn", "Speak naturally. Automatic turn detection is listening.", "recording")
        else:
            self.set_stage("Examiner speaking", "Please listen...", "examiner")

        if total_seconds > 0:
            elapsed = max(0, total_seconds - remaining)
            base = self.question_base_percent
            step = max(1, int((1 / self.total_questions) * 100))
            self.current_percent = min(100, base + int((elapsed / total_seconds) * step))
            self._draw_progress()

    def mark_recording(self) -> None:
        self.set_stage("Your turn", "Speak naturally. Automatic turn detection is listening.", "recording")

    def mark_processing(self) -> None:
        self.set_stage("Processing response", "Saving your answer and preparing the next prompt.", "processing")

    def animate_waveform(self, is_recording: bool) -> None:
        try:
            width = max(800, self.wave_canvas.winfo_width())
            height = max(170, self.wave_canvas.winfo_height())
            self.wave_canvas.delete("all")
        except tk.TclError:
            return

        center_y = height * 0.52
        left_pad = 40
        right_pad = width - 40
        self.wave_canvas.create_line(left_pad, center_y, right_pad, center_y, fill="#13204a", width=2)

        for radius in (220, 340, 470):
            self.wave_canvas.create_oval(
                width / 2 - radius,
                center_y - radius * 0.55,
                width / 2 + radius,
                center_y + radius * 0.55,
                outline="#101b42",
                width=1,
            )

        motion = 1.0 if is_recording or self.activity in {"recording", "examiner"} else 0.35
        for x in range(left_pad, right_pad, 12):
            t = (x - left_pad) / max(1, right_pad - left_pad)
            envelope = (
                0.10
                + 0.70 * math.exp(-((t - 0.22) / 0.055) ** 2)
                + 0.95 * math.exp(-((t - 0.50) / 0.050) ** 2)
                + 0.55 * math.exp(-((t - 0.76) / 0.060) ** 2)
            )
            wave = 0.55 + 0.45 * math.sin((t * 38) + self.phase)
            bar = 5 + 88 * envelope * wave * motion
            color = self._blend(BLUE, TEAL, t)
            self.wave_canvas.create_line(
                x,
                center_y - bar / 2,
                x,
                center_y + bar / 2,
                fill=color,
                width=4,
                capstyle="round",
            )

        for dot_x, dot_y in ((0.17, 0.26), (0.62, 0.18), (0.84, 0.70), (0.38, 0.38)):
            self.wave_canvas.create_oval(
                width * dot_x - 2,
                height * dot_y - 2,
                width * dot_x + 2,
                height * dot_y + 2,
                fill="#2446c7",
                outline="",
            )

        self.phase += 0.22 if is_recording else 0.08

    def _draw_part_tracker(self) -> None:
        try:
            self.part_canvas.delete("all")
        except tk.TclError:
            return
        parts = ("Part 1", "Part 2", "Part 3")
        current = parts.index(self.current_part) if self.current_part in parts else 0
        xs = (82, 260, 438)
        y = 52
        for idx in range(2):
            fill = BLUE if idx < current else "#26304e"
            self.part_canvas.create_line(xs[idx] + 16, y, xs[idx + 1] - 16, y, fill=fill, width=3)
        for idx, part in enumerate(parts):
            active = idx <= current
            self.part_canvas.create_text(xs[idx], 16, text=part, fill=TEXT if active else MUTED, font=("Segoe UI", 11))
            self.part_canvas.create_oval(
                xs[idx] - 15,
                y - 15,
                xs[idx] + 15,
                y + 15,
                fill=BLUE if idx == current else HEADER_BG,
                outline="#596584" if idx != current else BLUE,
                width=2,
            )
            self.part_canvas.create_text(xs[idx], y, text=str(idx + 1), fill=TEXT, font=("Segoe UI", 10, "bold"))

    def _draw_progress(self) -> None:
        try:
            self.progress_value.config(text=f"{self.current_percent}%")
            width = max(260, self.progress_canvas.winfo_width())
            self.progress_canvas.delete("all")
        except tk.TclError:
            return
        y = 9
        self.progress_canvas.create_line(4, y, width - 6, y, fill="#1b2647", width=7, capstyle="round")
        fill_width = 4 + (width - 10) * (self.current_percent / 100)
        self.progress_canvas.create_line(4, y, fill_width, y, fill=CYAN, width=7, capstyle="round")

    @staticmethod
    def _blend(start: str, end: str, ratio: float) -> str:
        ratio = min(1.0, max(0.0, ratio))
        s = tuple(int(start[i : i + 2], 16) for i in (1, 3, 5))
        e = tuple(int(end[i : i + 2], 16) for i in (1, 3, 5))
        mixed = tuple(int(sv + (ev - sv) * ratio) for sv, ev in zip(s, e))
        return f"#{mixed[0]:02x}{mixed[1]:02x}{mixed[2]:02x}"
