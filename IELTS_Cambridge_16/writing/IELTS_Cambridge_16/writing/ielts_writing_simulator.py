import json
import os
import threading
import time
import tkinter as tk
from datetime import datetime, timezone
from http.client import RemoteDisconnected
from tkinter import messagebox
import requests
from pathlib import Path
from PIL import Image, ImageTk

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "tests_data.json"
APP_TITLE = "Cambridge 16 Writing"
WRITING_OUTPUT_DIR_ENV = "IELTS_WRITING_OUTPUT_DIR"


def get_writing_output_dir():
    configured_dir = os.environ.get(WRITING_OUTPUT_DIR_ENV, "").strip()
    if configured_dir:
        return Path(configured_dir).expanduser().resolve()
    return PROJECT_DIR / "writing_outputs"

# ----------------------------------------------------------------------
# Modal Writing Task 1 API settings
# ----------------------------------------------------------------------
# This is the base URL of the deployed ASGI API from modal_api.py.
# The desktop submits the essay ONCE, receives a job ID immediately, and then
# polls /result/{job_id}. The GPU inference can take as long as it needs without
# keeping one fragile HTTP request open.
DEFAULT_WRITING_API_URL = (
    "https://moonlit101--ielts-writing-task1-api-ieltsmodel-evaluate.modal.run"
)
DEFAULT_WRITING_API_KEY = ""  # Kept for compatibility; Modal needs no API key.

# Individual submit/poll HTTP calls should be short. These values do NOT limit
# how long the model may run: the polling loop keeps checking the same job until
# Modal returns done or failed.
MODAL_TASK1_HTTP_TIMEOUT_SECONDS = 30
MODAL_TASK1_POLL_INTERVAL_SECONDS = 3
MODAL_TASK1_MAX_NEW_TOKENS = 250

# ----------------------------------------------------------------------
# Modal Writing Task 2 API settings
# ----------------------------------------------------------------------
# Task 2 is a separate Modal app because it uses a different LoRA and a
# different input format: topic + subject + content (NO image_description).
DEFAULT_TASK2_API_URL = (
    "https://moonlit101--ielts-writing-task2-api-task2model-evaluate.modal.run"
)
# These timeouts apply only to each short submit/poll HTTP request. They do not
# limit the model runtime; the client keeps polling the SAME job ID until done.
TASK2_HTTP_TIMEOUT_SECONDS = 30
TASK2_POLL_INTERVAL_SECONDS = 3
TASK2_MAX_NEW_TOKENS = 300

FEEDBACK_RESPONSE_KEYS = (
    "model_output",
    "feedback",
    "evaluation",
    "result",
    "output",
    "response",
    "generated_text",
)


class TemporaryModalUnavailable(RuntimeError):
    pass


def get_writing_api_config():
    base_url = DEFAULT_WRITING_API_URL.strip().rstrip("/")
    api_key = DEFAULT_WRITING_API_KEY.strip()
    return base_url, api_key


def get_writing_api_headers():
    return {
        "Content-Type": "application/json",
    }


def get_task2_api_config():
    base_url = DEFAULT_TASK2_API_URL.strip().rstrip("/")
    return base_url, ""


def get_task2_api_headers():
    return {
        "Content-Type": "application/json",
    }


class IELTSWritingSimulator:
    def __init__(self, default_book=None, default_test=None, default_mode=None, default_task=None):
        self.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        self.writing_output_dir = get_writing_output_dir()

        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry("1400x760")
        self.root.minsize(1100, 650)
        self.root.configure(bg="white")

        self.book_key = default_book
        self.test_key = default_test
        self.mode = default_mode
        self.active_task = default_task or "task1"

        self.total_seconds = 0
        self.remaining_seconds = 0
        self.timer_running = False
        self.finished = False
        self.timer_after_id = None

        self.answers = {"task1": "", "task2": ""}
        self.placeholder_active = {"task1": True, "task2": True}
        self.loaded_photo = None
        self.prompt_label = None
        self.current_image_path = None
        self.image_label = None
        self.api_status_label = None
        self.feedback_window = None
        self.feedback_text = None
        self.current_task1_job_id = None
        self.task1_polling_active = False
        self.task1_polling_lock = threading.Lock()
        self.task1_poll_started_at = None
        self.task2_job_id = None
        self.task2_polling_active = False
        self.task2_poll_started_at = None
        self.task2_payload = None
        self.task2_feedback_window = None
        self.task2_feedback_text = None
        self.task2_poll_generation = 0
        self.task2_submit_in_progress = False
        self.task2_polling_lock = threading.Lock()

        self.main_container = tk.Frame(self.root, bg="white")
        self.main_container.pack(fill="both", expand=True)

        if default_book and default_test and default_mode:
            self.start_session(default_mode, self.active_task)
        elif default_book and default_test:
            self.show_mode_screen()
        elif default_book:
            self.show_test_screen()
        else:
            self.show_book_screen()

    @property
    def current_book(self):
        return self.data[self.book_key]

    @property
    def current_test(self):
        return self.current_book["tests"][self.test_key]

    @property
    def current_tasks(self):
        return self.current_test["tasks"]

    def clear_screen(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def stop_timer_callback(self):
        if self.timer_after_id is not None:
            try:
                self.root.after_cancel(self.timer_after_id)
            except Exception:
                pass
            self.timer_after_id = None

    def header(self, text):
        header = tk.Frame(self.main_container, bg="#fff4f5", height=58)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text=text,
            font=("Arial", 17, "bold"),
            fg="#14213d",
            bg="#fff4f5",
        ).pack(expand=True)

    def show_book_screen(self):
        self.stop_timer_callback()
        self.clear_screen()
        self.header(APP_TITLE)

        body = tk.Frame(self.main_container, bg="white")
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Choose Cambridge 16",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#14213d",
        ).pack(pady=(95, 25))

        for key in ("Cambridge_16",):
            tk.Button(
                body,
                text=self.data[key]["name"],
                font=("Arial", 16, "bold"),
                width=32,
                height=2,
                bg="#008000",
                fg="white",
                activebackground="#006b00",
                activeforeground="white",
                relief="flat",
                command=lambda selected=key: self.choose_book(selected),
            ).pack(pady=12)

    def choose_book(self, book_key):
        self.book_key = book_key
        self.show_test_screen()

    def show_test_screen(self):
        self.stop_timer_callback()
        self.clear_screen()
        self.header(self.current_book["name"])

        body = tk.Frame(self.main_container, bg="white")
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=f"Choose {self.current_book['name']} test",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#14213d",
        ).pack(pady=(70, 25))

        for key in ("test_1", "test_2", "test_3", "test_4"):
            tk.Button(
                body,
                text=self.current_book["tests"][key]["name"],
                font=("Arial", 16, "bold"),
                width=34,
                height=2,
                bg="#008000",
                fg="white",
                activebackground="#006b00",
                activeforeground="white",
                relief="flat",
                command=lambda selected=key: self.choose_test(selected),
            ).pack(pady=9)

        tk.Button(
            body,
            text="Back",
            font=("Arial", 12),
            width=14,
            bg="white",
            fg="black",
            relief="solid",
            command=self.show_book_screen,
        ).pack(pady=(18, 0))

    def choose_test(self, test_key):
        self.test_key = test_key
        self.root.title(self.current_test["window_title"])
        self.show_mode_screen()

    def show_mode_screen(self):
        self.stop_timer_callback()
        self.clear_screen()
        self.header(self.current_test["window_title"])

        body = tk.Frame(self.main_container, bg="white")
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Choose your writing test mode",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#14213d",
        ).pack(pady=(95, 25))

        tk.Button(
            body,
            text="Together: Task 1 + Task 2 — 60 minutes",
            font=("Arial", 16, "bold"),
            width=42,
            height=2,
            bg="#008000",
            fg="white",
            activebackground="#006b00",
            activeforeground="white",
            relief="flat",
            command=lambda: self.start_session("together", "task1"),
        ).pack(pady=12)

        tk.Button(
            body,
            text="Separate: choose Task 1 or Task 2",
            font=("Arial", 16, "bold"),
            width=42,
            height=2,
            bg="#14213d",
            fg="white",
            activebackground="#0b1324",
            activeforeground="white",
            relief="flat",
            command=self.show_separate_choice,
        ).pack(pady=12)

        tk.Button(
            body,
            text="Back",
            font=("Arial", 12),
            width=14,
            bg="white",
            fg="black",
            relief="solid",
            command=self.show_test_screen,
        ).pack(pady=(24, 0))

    def show_separate_choice(self):
        self.clear_screen()
        self.header(self.current_test["window_title"])

        body = tk.Frame(self.main_container, bg="white")
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Choose separate task",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#14213d",
        ).pack(pady=(95, 25))

        tk.Button(
            body,
            text="Task 1 — 20 minutes",
            font=("Arial", 16, "bold"),
            width=32,
            height=2,
            bg="#008000",
            fg="white",
            activebackground="#006b00",
            activeforeground="white",
            relief="flat",
            command=lambda: self.start_session("separate", "task1"),
        ).pack(pady=12)

        tk.Button(
            body,
            text="Task 2 — 40 minutes",
            font=("Arial", 16, "bold"),
            width=32,
            height=2,
            bg="#008000",
            fg="white",
            activebackground="#006b00",
            activeforeground="white",
            relief="flat",
            command=lambda: self.start_session("separate", "task2"),
        ).pack(pady=12)

        tk.Button(
            body,
            text="Back",
            font=("Arial", 12),
            width=14,
            bg="white",
            fg="black",
            relief="solid",
            command=self.show_mode_screen,
        ).pack(pady=(24, 0))

    def start_session(self, mode, first_task):
        self.stop_timer_callback()
        self.mode = mode
        self.active_task = first_task
        self.answers = {"task1": "", "task2": ""}
        self.placeholder_active = {"task1": True, "task2": True}
        self.finished = False
        self.total_seconds = 60 * 60 if mode == "together" else self.current_tasks[first_task]["duration"]
        self.remaining_seconds = self.total_seconds
        self.timer_running = True
        self.show_writing_screen()
        self.update_timer()

    def show_writing_screen(self):
        self.clear_screen()

        title = self.current_test["window_title"]
        if self.mode == "separate":
            title = f"{title} ({self.current_tasks[self.active_task]['part']})"
        self.header(title)

        top_row = tk.Frame(self.main_container, bg="white")
        top_row.pack(fill="x", pady=(10, 7))
        self.timer_label = tk.Label(top_row, text="◷ 00:00:00", font=("Arial", 13, "bold"), bg="white", fg="black")
        self.timer_label.pack()

        if self.mode == "together":
            nav = tk.Frame(self.main_container, bg="white")
            nav.pack(fill="x", pady=(0, 8))
            self.task1_button = tk.Button(
                nav,
                text="Part 1",
                font=("Arial", 11, "bold"),
                width=12,
                relief="flat",
                command=lambda: self.switch_task("task1"),
            )
            self.task1_button.pack(side="left", padx=(12, 4))

            self.task2_button = tk.Button(
                nav,
                text="Part 2",
                font=("Arial", 11, "bold"),
                width=12,
                relief="flat",
                command=lambda: self.switch_task("task2"),
            )
            self.task2_button.pack(side="left", padx=4)

        self.instruction_bar = tk.Frame(self.main_container, bg="white", highlightbackground="#d7d7d7", highlightthickness=1)
        self.instruction_bar.pack(fill="x", padx=10)

        self.part_label = tk.Label(self.instruction_bar, font=("Arial", 11, "bold"), bg="white")
        self.part_label.pack(anchor="w", padx=14, pady=(7, 0))

        self.top_instruction_label = tk.Label(
            self.instruction_bar,
            font=("Arial", 12),
            bg="white",
            justify="left",
        )
        self.top_instruction_label.pack(anchor="w", padx=14, pady=(2, 7))

        self.paned = tk.PanedWindow(self.main_container, orient="horizontal", bg="#d0d0d0", sashwidth=4, sashrelief="raised")
        self.paned.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.left = tk.Frame(self.paned, bg="white")
        self.right = tk.Frame(self.paned, bg="white", padx=22, pady=22)
        self.paned.add(self.left, minsize=500, stretch="always")
        self.paned.add(self.right, minsize=430, stretch="always")

        # Keep the controls below the editor visible even when the available
        # height is reduced by the combined-mode navigation and instructions.
        self.right.grid_rowconfigure(0, weight=1)
        self.right.grid_rowconfigure(1, weight=0)
        self.right.grid_rowconfigure(2, weight=0)
        self.right.grid_columnconfigure(0, weight=1)

        self.left_canvas = tk.Canvas(self.left, bg="white", highlightthickness=0)
        self.left_scroll = tk.Scrollbar(self.left, orient="vertical", command=self.left_canvas.yview)
        self.left_canvas.configure(yscrollcommand=self.left_scroll.set)
        self.left_scroll.pack(side="right", fill="y")
        self.left_canvas.pack(side="left", fill="both", expand=True)

        self.left_content = tk.Frame(self.left_canvas, bg="white")
        self.left_window = self.left_canvas.create_window((0, 0), window=self.left_content, anchor="nw")
        self.left_content.bind("<Configure>", self.configure_left_scroll)
        self.left_canvas.bind("<Configure>", self.configure_left_scroll)

        self.answer_frame = tk.LabelFrame(
            self.right,
            font=("Arial", 10),
            bg="white",
            fg="black",
            padx=10,
            pady=10,
            labelanchor="n",
        )
        self.answer_frame.grid(row=0, column=0, sticky="nsew")

        self.answer_box = tk.Text(
            self.answer_frame,
            font=("Arial", 12),
            wrap="word",
            bd=0,
            relief="flat",
            undo=True,
            height=1,
        )
        self.answer_box.pack(fill="both", expand=True)
        self.answer_box.bind("<FocusIn>", self.clear_placeholder)
        self.answer_box.bind("<FocusOut>", self.restore_placeholder)
        self.answer_box.bind("<KeyPress>", self.prepare_answer_input)
        self.answer_box.bind("<KeyRelease>", self.update_word_count)

        bottom_row = tk.Frame(self.right, bg="white")
        bottom_row.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        self.count_label = tk.Label(bottom_row, text="Word Count: 0", font=("Arial", 10, "italic"), bg="white", fg="black")
        self.count_label.pack(side="left")

        self.submit_button = tk.Button(
            bottom_row,
            text="Submit ➤",
            font=("Arial", 11, "bold"),
            bg="#008000",
            fg="white",
            activebackground="#006b00",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=7,
            command=self.submit_answer,
            state="normal",
        )
        self.submit_button.pack(side="right")

        self.api_status_label = tk.Label(
            self.right,
            text="Modal GPU API: will run after Submit for Task 1",
            font=("Arial", 9, "italic"),
            bg="white",
            fg="#666666",
            anchor="w",
            justify="left",
        )
        self.api_status_label.grid(row=2, column=0, sticky="ew", pady=(6, 0))

        self.render_task()

    def configure_left_scroll(self, event=None):
        self.left_canvas.configure(scrollregion=self.left_canvas.bbox("all"))
        canvas_width = self.left_canvas.winfo_width()
        self.left_canvas.itemconfigure(self.left_window, width=canvas_width)

        # This fixes the problem where long question lines were cut off.
        if self.prompt_label is not None:
            self.prompt_label.configure(wraplength=max(260, canvas_width - 34))

        # Keep Task 1 images fitted inside the visible left panel.
        self.update_image_display()

    def update_image_display(self):
        if self.image_label is None or self.current_image_path is None:
            return

        try:
            img = Image.open(self.current_image_path)
            resample_filter = getattr(Image, "Resampling", Image).LANCZOS

            canvas_width = max(300, self.left_canvas.winfo_width())
            max_width = max(260, canvas_width - 40)
            max_height = 720

            img.thumbnail((max_width, max_height), resample_filter)
            self.loaded_photo = ImageTk.PhotoImage(img)
            self.image_label.configure(image=self.loaded_photo)
            self.left_canvas.configure(scrollregion=self.left_canvas.bbox("all"))
        except Exception:
            pass

    def format_time(self, seconds):
        seconds = max(0, int(seconds))
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def update_timer(self):
        if not self.timer_running:
            return

        self.timer_label.config(text=f"◷ {self.format_time(self.remaining_seconds)}")

        if self.remaining_seconds <= 0:
            self.time_up()
            return

        self.remaining_seconds -= 1
        self.timer_after_id = self.root.after(1000, self.update_timer)

    def time_up(self):
        self.timer_running = False
        self.finished = True
        self.save_current_text()
        self.answer_box.config(state="disabled")
        self.submit_button.config(state="normal")
        messagebox.showinfo("Time is up", "Time is finished. You can now submit your answer.")

    def switch_task(self, task_key):
        if self.active_task == task_key:
            return
        self.save_current_text()
        self.active_task = task_key
        self.render_task()

    def render_task(self):
        task = self.current_tasks[self.active_task]

        if self.mode == "together":
            active_bg = "#008000"
            inactive_bg = "#e9e9e9"
            self.task1_button.config(
                bg=active_bg if self.active_task == "task1" else inactive_bg,
                fg="white" if self.active_task == "task1" else "black",
            )
            self.task2_button.config(
                bg=active_bg if self.active_task == "task2" else inactive_bg,
                fg="white" if self.active_task == "task2" else "black",
            )

        self.part_label.config(text=task["part"])
        self.top_instruction_label.config(text=task["top_instruction"])
        self.answer_frame.config(text=task["answer_title"])

        for widget in self.left_content.winfo_children():
            widget.destroy()

        self.prompt_label = tk.Label(
            self.left_content,
            text=task["text"],
            font=("Arial", 13),
            bg="white",
            justify="left",
            anchor="nw",
            wraplength=max(260, self.left_canvas.winfo_width() - 34),
        )
        self.prompt_label.pack(anchor="w", fill="x", padx=12, pady=(14, 18))

        image_path = task.get("image")
        self.current_image_path = None
        self.image_label = None

        if image_path:
            full_image_path = PROJECT_DIR / image_path
            try:
                self.current_image_path = full_image_path
                self.image_label = tk.Label(self.left_content, bg="white")
                self.image_label.pack(anchor="w", padx=12, pady=(0, 18))
                self.update_image_display()
            except Exception:
                self.loaded_photo = None
                self.current_image_path = None
                self.image_label = tk.Label(
                    self.left_content,
                    text=(
                        "Chart image could not be opened.\n"
                        "Expected image here:\n"
                        f"{full_image_path}"
                    ),
                    font=("Arial", 12),
                    bg="white",
                    fg="red",
                    justify="left",
                    wraplength=680,
                )
                self.image_label.pack(anchor="w", padx=12, pady=(0, 18))
        else:
            self.loaded_photo = None

        self.answer_box.config(state="normal")
        self.answer_box.delete("1.0", "end")

        if self.answers[self.active_task]:
            self.placeholder_active[self.active_task] = False
            self.answer_box.insert("1.0", self.answers[self.active_task])
            self.answer_box.config(fg="black")
        else:
            self.placeholder_active[self.active_task] = True
            self.answer_box.insert("1.0", task["placeholder"])
            self.answer_box.config(fg="#777777")

        if self.finished:
            self.answer_box.config(state="disabled")

        self.update_word_count()
        self.configure_left_scroll()

    def save_current_text(self):
        if not hasattr(self, "answer_box"):
            return

        if self.placeholder_active.get(self.active_task, True):
            self.answers[self.active_task] = ""
        else:
            self.answers[self.active_task] = self.answer_box.get("1.0", "end").strip()

    def current_answer(self):
        if self.placeholder_active.get(self.active_task, True):
            return ""
        return self.answer_box.get("1.0", "end").strip()

    def update_word_count(self, event=None):
        if not hasattr(self, "count_label"):
            return

        words = len(self.current_answer().split())
        self.count_label.config(text=f"Word Count: {words}")

    def clear_placeholder(self, event=None):
        if self.finished:
            return

        if self.placeholder_active.get(self.active_task, True):
            self.answer_box.delete("1.0", "end")
            self.answer_box.config(fg="black")
            self.placeholder_active[self.active_task] = False
            self.update_word_count()

    def prepare_answer_input(self, event=None):
        """Remove a visible placeholder before the first real key is inserted."""
        ignored_keys = {
            "Alt_L",
            "Alt_R",
            "Control_L",
            "Control_R",
            "Shift_L",
            "Shift_R",
            "Caps_Lock",
            "Left",
            "Right",
            "Up",
            "Down",
            "Home",
            "End",
            "Prior",
            "Next",
        }
        if event is None or event.keysym not in ignored_keys:
            self.clear_placeholder()

    def restore_placeholder(self, event=None):
        if self.finished:
            return

        if not self.answer_box.get("1.0", "end").strip():
            task = self.current_tasks[self.active_task]
            self.answer_box.insert("1.0", task["placeholder"])
            self.answer_box.config(fg="#777777")
            self.placeholder_active[self.active_task] = True
            self.update_word_count()

        self.save_current_text()

    def submit_answer(self):
        self.save_current_text()

        has_task1_answer = bool(self.answers.get("task1", "").strip())
        has_task2_answer = bool(self.answers.get("task2", "").strip())

        if self.mode == "separate" and self.active_task == "task1" and not has_task1_answer:
            self.set_api_status("Task 1 answer is empty; Modal evaluation was not sent.")
            messagebox.showwarning("Empty answer", "Please type your Task 1 answer before submitting.")
            return False

        if self.mode == "separate" and self.active_task == "task2" and not has_task2_answer:
            self.set_api_status("Task 2 essay is empty; Modal evaluation was not sent.")
            messagebox.showwarning("Empty answer", "Please type your Task 2 essay before submitting.")
            return False

        if self.mode == "together" and not has_task1_answer and not has_task2_answer:
            self.set_api_status("No writing answers were submitted.")
            messagebox.showwarning("Empty answers", "Please type at least one writing answer before submitting.")
            return False

        self.timer_running = False
        self.finished = True
        self.answer_box.config(state="disabled")
        self.submit_button.config(state="disabled")

        if self.mode == "together":
            part1_words = len(self.answers["task1"].split())
            part2_words = len(self.answers["task2"].split())
            messagebox.showinfo(
                "Submit",
                f"Submitted.\nTime left: {self.format_time(self.remaining_seconds)}\n"
                f"Part 1 Word Count: {part1_words}\nPart 2 Word Count: {part2_words}\n\n"
                "Task 1 and Task 2 will both be sent to Modal "
                "when answers are present.",
            )
            if has_task1_answer:
                self.submit_task1_to_modal_after_submit()
            else:
                self.set_api_status("Task 1 answer is empty; Task 1 evaluation was not sent.")

            if has_task2_answer:
                self.submit_task2_to_modal_after_submit()
            else:
                self.show_task2_feedback_window(
                    "Task 2 essay is empty; Task 2 evaluation was not sent."
                )
        else:
            words = len(self.answers[self.active_task].split())
            messagebox.showinfo(
                "Submit",
                f"Submitted.\nTime left: {self.format_time(self.remaining_seconds)}\nWord Count: {words}",
            )
            if self.active_task == "task1":
                self.submit_task1_to_modal_after_submit()
            else:
                self.submit_task2_to_modal_after_submit()

        return True

    # ------------------------------------------------------------------
    # Modal Writing Task 1 API integration
    # ------------------------------------------------------------------
    def set_api_status(self, text):
        if self.api_status_label is not None:
            try:
                self.api_status_label.config(text=text)
            except Exception:
                pass

    def get_task1_api_payload(self):
        """Build the Modal model input: topic, subject, image_description, content."""
        task = self.current_tasks["task1"]
        content = self.answers.get("task1", "").strip()
        subject = f"{task.get('text', '').strip()}\n\n{task.get('top_instruction', '').strip()}".strip()
        return {
            "topic": task.get("topic", "Task 1"),
            "subject": subject,
            "image_description": task.get("image_description", ""),
            "content": content,
        }

    def submit_task1_to_modal_after_submit(self):
        """Submit Task 1 once to Modal, then poll the same GPU job until done."""
        payload = self.get_task1_api_payload()
        payload["max_new_tokens"] = MODAL_TASK1_MAX_NEW_TOKENS

        if not payload["content"]:
            self.set_api_status("Task 1 answer is empty; Modal evaluation was not sent.")
            self.submit_button.config(state="normal")
            return

        endpoint, _ = get_writing_api_config()
        if not endpoint:
            self.set_api_status("Modal API URL is empty.")
            self.show_feedback_window(
                "Modal Writing API not configured.\n\n"
                "Set DEFAULT_WRITING_API_URL near the top of "
                "ielts_writing_simulator.py to the deployed Modal ASGI URL."
            )
            self.submit_button.config(state="normal")
            return

        with self.task1_polling_lock:
            if self.task1_polling_active:
                job_text = self.current_task1_job_id or "not assigned yet"
                self.set_api_status("A Task 1 evaluation is already in progress.")
                self.show_feedback_window(
                    "A Task 1 evaluation is already in progress on Modal.\n\n"
                    f"Job ID: {job_text}\n\n"
                    "The essay will not be submitted a second time."
                )
                return
            self.task1_polling_active = True
            self.current_task1_job_id = None
            self.task1_poll_started_at = time.time()

        self.submit_button.config(state="disabled")
        self.set_api_status("Submitting Task 1 to Modal once...")
        self.show_feedback_window(
            "Submitting your Task 1 answer to Modal...\n\n"
            "The app will receive a job ID, then keep checking that same job "
            "until the model responds. The essay is not repeatedly resubmitted."
        )

        threading.Thread(
            target=self._submit_task1_with_modal_thread,
            args=(payload,),
            daemon=True,
        ).start()

    def _submit_task1_with_modal_thread(self, payload):
        """Submit once, then poll without blocking the Tkinter GUI."""
        started = time.time()
        endpoint, _ = get_writing_api_config()
        headers = get_writing_api_headers()

        try:
            # This request only creates the remote GPU job. It should return a
            # job ID quickly; the long model generation happens separately.
            response = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=MODAL_TASK1_HTTP_TIMEOUT_SECONDS,
                allow_redirects=True,
            )
            response.raise_for_status()

            try:
                data = response.json()
            except ValueError as exc:
                raise ValueError(
                    f"Modal submit returned invalid JSON: {response.text.strip()}"
                ) from exc

            if not isinstance(data, dict):
                raise ValueError("Modal submit returned JSON that is not an object.")

            job_id = str(data.get("job_id") or "").strip()
            if not job_id:
                raise ValueError(
                    "Modal submit did not return a job_id. "
                    f"Response: {json.dumps(data, ensure_ascii=False)}"
                )

            with self.task1_polling_lock:
                self.current_task1_job_id = job_id

            self.save_latest_task1_job(
                job_id=job_id,
                api_url=endpoint,
                status="queued",
                payload=payload,
                submitted_at=datetime.now(timezone.utc).isoformat(),
            )

            self.root.after(
                0,
                lambda: (
                    self.set_api_status("Modal job queued; waiting for the model..."),
                    self.show_feedback_window(
                        "Task 1 was submitted once.\n\n"
                        f"Job ID: {job_id}\n\n"
                        "Waiting for the Modal GPU/model to finish. "
                        "You can keep this window open; the Tkinter GUI remains responsive."
                    ),
                ),
            )

            self._poll_task1_modal_job(job_id, payload, endpoint, started)

        except Exception as exc:
            # A failure here happened before we received a usable job ID. We do
            # not automatically POST the essay again because doing so could
            # accidentally create a duplicate GPU evaluation.
            message = self.format_modal_error(exc)
            saved_response = self.build_saved_response(
                payload=payload,
                api_url=endpoint,
                job_id=self.current_task1_job_id,
                status="failed",
                elapsed=time.time() - started,
                server_response=self.error_response_from_exception(exc),
            )
            self.root.after(
                0,
                lambda: self._show_task1_modal_error(
                    message,
                    saved_response,
                    mark_finished=True,
                ),
            )

    def _poll_task1_modal_job(self, job_id, payload, endpoint, started):
        """Poll one Modal call ID indefinitely until it returns done or failed."""
        headers = get_writing_api_headers()
        last_status = "queued"

        while True:
            with self.task1_polling_lock:
                if (
                    not self.task1_polling_active
                    or self.current_task1_job_id != job_id
                ):
                    return

            try:
                response = requests.get(
                    f"{endpoint}/result/{job_id}",
                    headers=headers,
                    timeout=MODAL_TASK1_HTTP_TIMEOUT_SECONDS,
                    allow_redirects=True,
                )

                # 502/503/504 are treated as a temporary problem with the web
                # endpoint. The GPU job ID is preserved and we keep polling it.
                if response.status_code in (502, 503, 504):
                    raise TemporaryModalUnavailable(
                        f"Temporary Modal HTTP {response.status_code}"
                    )

                if response.status_code not in (200, 202):
                    response.raise_for_status()

                try:
                    data = response.json()
                except ValueError as exc:
                    raise ValueError(
                        f"Modal result returned invalid JSON: {response.text.strip()}"
                    ) from exc

            except Exception as exc:
                if self.is_temporary_poll_error(exc):
                    self.root.after(
                        0,
                        lambda: self.set_api_status(
                            "Modal web connection interrupted; checking the same job again..."
                        ),
                    )
                    time.sleep(MODAL_TASK1_POLL_INTERVAL_SECONDS)
                    continue

                message = self.format_modal_error(exc)
                saved_response = self.build_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="failed",
                    elapsed=time.time() - started,
                    server_response=self.error_response_from_exception(exc),
                )
                self.root.after(
                    0,
                    lambda: self._show_task1_modal_error(
                        message,
                        saved_response,
                        mark_finished=True,
                    ),
                )
                return

            if not isinstance(data, dict):
                message = "[Invalid Modal response]\nModal result is not a JSON object."
                saved_response = self.build_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="failed",
                    elapsed=time.time() - started,
                    server_response={"result": data},
                )
                self.root.after(
                    0,
                    lambda: self._show_task1_modal_error(
                        message,
                        saved_response,
                        mark_finished=True,
                    ),
                )
                return

            status = str(data.get("status", "")).strip().lower()

            if response.status_code == 202 or status in ("queued", "running"):
                last_status = status or "running"
                self.save_latest_task1_job(
                    job_id=job_id,
                    api_url=endpoint,
                    status=last_status,
                    payload=payload,
                )
                status_text = (
                    "Modal pipeline queued; waiting to start..."
                    if last_status == "queued"
                    else "Modal is processing Task 1 (Stage 1 and server-side Stage 2)..."
                )
                self.root.after(
                    0,
                    lambda text=status_text: self.set_api_status(text),
                )
                time.sleep(MODAL_TASK1_POLL_INTERVAL_SECONDS)
                continue

            if status == "failed" or data.get("ok") is False:
                error_text = str(data.get("error") or "The Modal GPU job failed.")
                self.save_latest_task1_job(
                    job_id=job_id,
                    api_url=endpoint,
                    status="failed",
                    payload=payload,
                )
                saved_response = self.build_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="failed",
                    elapsed=time.time() - started,
                    server_response=data,
                )
                self.root.after(
                    0,
                    lambda: self._show_task1_modal_error(
                        "[Modal evaluation failed]\n" + error_text,
                        saved_response,
                        mark_finished=True,
                    ),
                )
                return

            if status == "done":
                feedback = self.extract_feedback_from_result(data)
                if not feedback.strip():
                    saved_response = self.build_saved_response(
                        payload=payload,
                        api_url=endpoint,
                        job_id=job_id,
                        status="failed",
                        elapsed=time.time() - started,
                        server_response=data,
                    )
                    self.root.after(
                        0,
                        lambda: self._show_task1_modal_error(
                            "[Invalid Modal response]\nModal returned an empty evaluation.",
                            saved_response,
                            mark_finished=True,
                        ),
                    )
                    return

                self.save_latest_task1_job(
                    job_id=job_id,
                    api_url=endpoint,
                    status="done",
                    payload=payload,
                )

                detailed_report = data.get("detailed_report")
                stage2_error = str(data.get("stage2_error") or "").strip()

                if isinstance(detailed_report, dict):
                    try:
                        full_response = self._save_server_stage2_report(
                            payload=payload,
                            modal_output=feedback,
                            detailed_report=detailed_report,
                            modal_response=data,
                            endpoint=endpoint,
                            job_id=job_id,
                            started=started,
                        )
                    except Exception as exc:
                        full_response = self.build_saved_response(
                            payload=payload,
                            api_url=endpoint,
                            job_id=job_id,
                            status="modal_done_stage2_save_failed",
                            elapsed=time.time() - started,
                            server_response=data,
                        )
                        full_response["modal_evaluation"] = feedback
                        full_response["detailed_report"] = detailed_report
                        full_response["stage2_error"] = (
                            "Stage 2 completed on Modal/Ollama Cloud, but the local "
                            f"JSON/Word report could not be saved: {type(exc).__name__}: {exc}"
                        )
                        self.root.after(
                            0,
                            lambda error=full_response["stage2_error"], saved=full_response: 
                                self._show_modal_stage2_error(feedback, error, saved),
                        )
                        return

                    self.root.after(
                        0,
                        lambda saved=full_response: self._show_modal_pipeline_result(
                            feedback,
                            saved,
                        ),
                    )
                    return

                if stage2_error:
                    full_response = self.build_saved_response(
                        payload=payload,
                        api_url=endpoint,
                        job_id=job_id,
                        status="modal_done_stage2_failed",
                        elapsed=time.time() - started,
                        server_response=data,
                    )
                    full_response["modal_evaluation"] = feedback
                    full_response["detailed_report"] = None
                    full_response["stage2_error"] = stage2_error
                    self.root.after(
                        0,
                        lambda error=stage2_error, saved=full_response: 
                            self._show_modal_stage2_error(feedback, error, saved),
                    )
                    return

                full_response = self.build_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="modal_done_stage2_missing",
                    elapsed=time.time() - started,
                    server_response=data,
                )
                self.root.after(
                    0,
                    lambda saved=full_response: self._show_modal_stage2_error(
                        feedback,
                        "Modal returned Stage 1, but no Stage 2 report or Stage 2 error was present.",
                        saved,
                    ),
                )
                return

            # Unknown status: keep the exact response visible instead of looping
            # forever on a malformed API response.
            saved_response = self.build_saved_response(
                payload=payload,
                api_url=endpoint,
                job_id=job_id,
                status="failed",
                elapsed=time.time() - started,
                server_response=data,
            )
            self.root.after(
                0,
                lambda: self._show_task1_modal_error(
                    "[Unexpected Modal job status]\n"
                    + json.dumps(data, ensure_ascii=False, indent=2),
                    saved_response,
                    mark_finished=True,
                ),
            )
            return

    def _save_server_stage2_report(
        self,
        payload,
        modal_output,
        detailed_report,
        modal_response,
        endpoint,
        job_id,
        started,
    ):
        """Save the server-generated Ollama report locally as JSON and DOCX.

        Ollama Cloud has already run on Modal. This method does not use an API
        key and does not make any Ollama network request from the student PC.
        """
        from ielts_ollama_cloud_word_report import (
            DEFAULT_REPORT_DOCX,
            DEFAULT_REPORT_JSON,
            build_combined_result,
            build_word_report,
            normalize_report,
            parse_modal_evaluation,
        )

        evaluation = parse_modal_evaluation(modal_output)
        normalized_report = normalize_report(
            dict(detailed_report),
            payload["subject"],
            payload["content"],
            evaluation,
        )
        normalized_report["final_band_score"] = evaluation["final_band_score"]

        output_dir = self.writing_output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        json_path = output_dir / DEFAULT_REPORT_JSON
        docx_path = output_dir / DEFAULT_REPORT_DOCX

        build_word_report(normalized_report, payload["content"], docx_path)
        combined = build_combined_result(
            modal_output=modal_output,
            evaluation=evaluation,
            detailed_report=normalized_report,
            report_json_path=json_path,
            report_docx_path=docx_path,
        )
        json_path.write_text(
            json.dumps(combined, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        full_response = self.build_saved_response(
            payload=payload,
            api_url=endpoint,
            job_id=job_id,
            status="done",
            elapsed=time.time() - started,
            server_response=modal_response,
        )
        full_response.update(combined)
        full_response["stage2_provider"] = modal_response.get(
            "stage2_provider", "Ollama Cloud"
        )
        full_response["stage2_model"] = modal_response.get(
            "stage2_model", "gpt-oss:120b"
        )
        return full_response

    def _show_modal_stage1_result(self, modal_output, full_response):
        self.set_api_status(
            "Modal Stage 1 completed. Waiting for server-side Ollama Cloud Stage 2..."
        )
        self.show_feedback_window(
            modal_output
            + "\n\nWaiting for server-side Ollama Cloud Stage 2..."
        )
        self.save_task1_feedback_files(modal_output, full_response)

    def _show_modal_pipeline_result(self, modal_output, full_response):
        self._mark_task1_polling_finished()
        self.set_api_status("Modal Stage 1 and server-side Ollama Cloud Stage 2 completed.")
        display = (
            modal_output
            + "\n\nStage 2 detailed report created.\n\n"
            + f"JSON: {full_response['report_json_path']}\n"
            + f"Word: {full_response['report_docx_path']}"
        )
        self.show_feedback_window(display)
        self.save_task1_feedback_files(modal_output, full_response)

    def _show_modal_stage2_error(self, modal_output, error, full_response):
        self._mark_task1_polling_finished()
        self.set_api_status("Modal evaluation completed; Stage 2 report failed.")
        self.show_feedback_window(
            modal_output
            + "\n\n[Stage 2 report error]\n"
            + error
            + "\n\nThe Modal evaluation above was preserved unchanged."
        )
        self.save_task1_feedback_files(modal_output, full_response)

    def is_modal_retryable_error(self, exc):
        if isinstance(
            exc,
            (requests.Timeout, requests.ConnectionError, RemoteDisconnected),
        ):
            return True
        response = getattr(exc, "response", None)
        return response is not None and response.status_code in (429, 502, 503, 504)

    def format_modal_error(self, exc):
        if isinstance(exc, (requests.ConnectionError, RemoteDisconnected)):
            return (
                "[Modal connection problem]\n"
                "The desktop could not complete this short Modal web request. "
                "If a job ID had already been created, the polling code keeps checking "
                "that same job instead of resubmitting the essay."
            )

        if isinstance(exc, requests.HTTPError):
            response = exc.response
            status = response.status_code if response is not None else None
            detail = response.text.strip() if response is not None else str(exc)
            if status == 404:
                return (
                    "[Modal endpoint not found]\n"
                    "Check DEFAULT_WRITING_API_URL and redeploy modal_api.py.\n\n"
                    + detail
                )
            if status == 422:
                return f"[Invalid Task 1 payload]\nModal returned HTTP 422.\n\n{detail}"
            return f"[Modal returned an error]\nHTTP {status}\n\n{detail}"

        if isinstance(exc, ValueError):
            return f"[Invalid Modal response]\n{exc}"

        return f"[Error contacting Modal Writing API]\n{exc}"

    def extract_feedback_from_result(self, data):
        for key in FEEDBACK_RESPONSE_KEYS:
            value = data.get(key)
            if value is not None:
                if isinstance(value, (dict, list)):
                    return json.dumps(value, ensure_ascii=False, indent=2)
                return str(value)
        return ""

    def is_temporary_poll_error(self, exc):
        if isinstance(exc, (TemporaryModalUnavailable, requests.Timeout, requests.ConnectionError, RemoteDisconnected)):
            return True
        response = getattr(exc, "response", None)
        if response is not None and response.status_code in (502, 503, 504):
            return True
        return "RemoteDisconnected" in repr(exc)

    def _mark_task1_polling_finished(self):
        with self.task1_polling_lock:
            self.task1_polling_active = False

    def save_latest_task1_job(self, job_id, api_url, status, payload=None, submitted_at=None):
        out_dir = self.writing_output_dir
        out_dir.mkdir(exist_ok=True)

        existing = self.load_latest_task1_job() or {}
        data = {
            "job_id": job_id,
            "api_url": api_url,
            "submitted_at": submitted_at or existing.get("submitted_at") or datetime.now(timezone.utc).isoformat(),
            "status": status,
        }
        if payload:
            data.update(
                {
                    "topic": payload.get("topic", ""),
                    "subject": payload.get("subject", ""),
                    "image_description": payload.get("image_description", ""),
                    "student_answer": payload.get("content", ""),
                }
            )

        (out_dir / "latest_task1_job.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_latest_task1_job(self):
        path = self.writing_output_dir / "latest_task1_job.json"
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None

    def error_response_from_exception(self, exc):
        response = getattr(exc, "response", None)
        if response is None:
            return {"error": str(exc)}

        text = response.text.strip()
        try:
            body = response.json()
        except ValueError:
            body = {"raw_text": text}

        return {
            "http_status": response.status_code,
            "body": body,
        }

    def build_saved_response(self, payload, api_url, job_id, status, elapsed, server_response):
        return {
            "topic": payload["topic"],
            "subject": payload["subject"],
            "image_description": payload["image_description"],
            "student_answer": payload["content"],
            "api_url": api_url,
            "job_id": job_id,
            "status": status,
            "elapsed_seconds": round(elapsed, 2),
            "server_response": server_response,
        }

    def _show_task1_modal_error(self, message, full_response, mark_finished=False):
        if mark_finished:
            self._mark_task1_polling_finished()
        status = full_response.get("status")
        self.set_api_status(
            "Evaluation failed."
            if status == "failed"
            else "Task 1 API status changed. See feedback window."
        )
        self.show_feedback_window(message)
        self.save_task1_feedback_files(message, full_response)
        if mark_finished and self.submit_button is not None:
            self.submit_button.config(state="normal")

    def show_feedback_window(self, text):
        if self.feedback_window is None or not self.feedback_window.winfo_exists():
            self.feedback_window = tk.Toplevel(self.root)
            self.feedback_window.title("Task 1 Modal Model Feedback")
            self.feedback_window.geometry("850x650")
            self.feedback_window.configure(bg="white")

            self.feedback_text = tk.Text(
                self.feedback_window,
                wrap="word",
                font=("Arial", 11),
                bg="#f7f7f7",
                fg="black",
            )
            self.feedback_text.pack(fill="both", expand=True, padx=12, pady=12)

        self.feedback_text.config(state="normal")
        self.feedback_text.delete("1.0", "end")
        self.feedback_text.insert("1.0", text)
        self.feedback_text.config(state="disabled")
        self.feedback_window.lift()

    def save_task1_feedback_files(self, model_output, full_response):
        out_dir = self.writing_output_dir
        out_dir.mkdir(exist_ok=True)

        (out_dir / "latest_task1_feedback.txt").write_text(model_output, encoding="utf-8")
        (out_dir / "latest_task1_response.json").write_text(
            json.dumps(full_response, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Modal Writing Task 2 API integration
    # ------------------------------------------------------------------
    def get_task2_api_payload(self):
        """Build Task 2 input: topic + subject + content, with NO image field."""
        task = self.current_tasks["task2"]
        subject = f"{task.get('text', '').strip()}\n\n{task.get('top_instruction', '').strip()}".strip()
        student_essay = self.answers.get("task2", "").strip()
        return {
            "topic": task.get("topic", "IELTS Academic Writing Task 2"),
            "subject": subject,
            "content": student_essay,
            "max_new_tokens": TASK2_MAX_NEW_TOKENS,
        }

    def submit_task2_to_modal_after_submit(self):
        """Submit Task 2 exactly once to Modal, then poll the returned job ID."""
        payload = self.get_task2_api_payload()

        if not payload["content"]:
            self.set_api_status("Task 2 essay is empty; Modal evaluation was not sent.")
            messagebox.showwarning("Empty answer", "Please type your Task 2 essay before submitting.")
            if self.submit_button is not None:
                self.submit_button.config(state="normal")
            return

        endpoint, _ = get_task2_api_config()
        if not endpoint:
            self.set_api_status("Task 2 Modal API URL is not configured.")
            self.show_task2_feedback_window(
                "Task 2 Modal API not configured.\n\n"
                "Set DEFAULT_TASK2_API_URL near the top of ielts_writing_simulator.py "
                "to the deployed modal_task2_api.py URL."
            )
            if self.submit_button is not None:
                self.submit_button.config(state="normal")
            return

        with self.task2_polling_lock:
            if self.task2_submit_in_progress or self.task2_polling_active:
                self.set_api_status("A Task 2 evaluation is already in progress.")
                job_text = self.task2_job_id or "not assigned yet"
                self.show_task2_feedback_window(
                    "A Task 2 evaluation is already in progress on Modal.\n\n"
                    f"Job ID: {job_text}\n\n"
                    "The same essay will not be submitted again."
                )
                return
            self.task2_submit_in_progress = True
            self.task2_polling_active = True
            self.task2_poll_generation += 1
            generation = self.task2_poll_generation
            self.task2_job_id = None
            self.task2_payload = payload
            self.task2_poll_started_at = time.time()

        if self.submit_button is not None:
            self.submit_button.config(state="disabled")
        self.set_api_status("Submitting Task 2 to Modal once...")
        self.show_task2_feedback_window(
            "Submitting your Task 2 essay to Modal...\n\n"
            "The app will receive a job ID, then keep checking that same job until "
            "the Task 2 model and server-side Ollama Cloud report are finished."
        )

        threading.Thread(
            target=self._submit_task2_with_modal_thread,
            args=(payload, generation),
            daemon=True,
        ).start()

    def resume_latest_task2_job(self):
        """Resume polling a saved Modal Task 2 job without resubmitting."""
        latest_job = self.load_latest_task2_job()
        if not latest_job:
            self.set_api_status("No saved Task 2 job was found to resume.")
            return

        status = str(latest_job.get("status", "")).lower()
        resumable_statuses = {"queued", "running", "temporarily unavailable"}
        if status not in resumable_statuses:
            self.set_api_status(f"Saved Task 2 job status is not resumable: {status or '(missing)' }.")
            return

        job_id = latest_job.get("job_id")
        endpoint = latest_job.get("api_url") or get_task2_api_config()[0]
        if not job_id:
            self.set_api_status("Saved Task 2 job file does not contain a job ID.")
            return

        payload = {
            "topic": latest_job.get("topic", "IELTS Academic Writing Task 2"),
            "subject": latest_job.get("subject", ""),
            "content": latest_job.get("student_answer", ""),
            "max_new_tokens": TASK2_MAX_NEW_TOKENS,
        }

        with self.task2_polling_lock:
            if self.task2_polling_active and self.task2_job_id == job_id:
                self.set_api_status("This Task 2 job is already being checked.")
                return
            self.task2_polling_active = True
            self.task2_submit_in_progress = False
            self.task2_poll_generation += 1
            generation = self.task2_poll_generation
            self.task2_job_id = job_id
            self.task2_payload = payload
            self.task2_poll_started_at = time.time()

        self.set_api_status("Resuming Task 2 Modal job polling...")
        self.show_task2_feedback_window(f"Resuming saved Task 2 Modal job.\n\nJob ID: {job_id}")
        threading.Thread(
            target=self._poll_task2_modal_job_thread,
            args=(job_id, payload, endpoint, generation),
            daemon=True,
        ).start()

    def _submit_task2_with_modal_thread(self, payload, generation):
        """Submit once, then poll Modal without blocking the Tkinter GUI."""
        started = time.time()
        endpoint, _ = get_task2_api_config()
        headers = get_task2_api_headers()

        try:
            response = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=TASK2_HTTP_TIMEOUT_SECONDS,
                allow_redirects=True,
            )
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError("Task 2 Modal submit returned JSON that is not an object.")

            job_id = str(data.get("job_id") or "").strip()
            if not job_id:
                raise ValueError(
                    "Task 2 Modal submit did not return a job_id. "
                    f"Response: {json.dumps(data, ensure_ascii=False)}"
                )

            with self.task2_polling_lock:
                if generation != self.task2_poll_generation:
                    return
                self.task2_job_id = job_id
                self.task2_submit_in_progress = False

            self.save_latest_task2_job(
                job_id=job_id,
                api_url=endpoint,
                status="queued",
                payload=payload,
                submitted_at=datetime.now(timezone.utc).isoformat(),
            )

            self.root.after(
                0,
                lambda: (
                    self.set_api_status("Task 2 Modal job queued; waiting for the model..."),
                    self.show_task2_feedback_window(
                        "Task 2 was submitted once.\n\n"
                        f"Job ID: {job_id}\n\n"
                        "Waiting for the Task 2 Modal GPU/model. The Tkinter GUI remains responsive."
                    ),
                ),
            )
            self._poll_task2_modal_job(job_id, payload, endpoint, generation, started)

        except Exception as exc:
            elapsed = time.time() - started
            message = self.format_task2_modal_error(exc)
            saved_response = self.build_task2_saved_response(
                payload=payload,
                api_url=endpoint,
                job_id=self.task2_job_id,
                status="failed",
                elapsed=elapsed,
                server_response=self.error_response_from_exception(exc),
            )
            self.root.after(
                0,
                lambda: self._show_task2_modal_error(
                    message, saved_response, generation, mark_finished=True
                ),
            )

    def _poll_task2_modal_job_thread(self, job_id, payload, endpoint, generation):
        self._poll_task2_modal_job(job_id, payload, endpoint, generation, time.time())

    def _poll_task2_modal_job(self, job_id, payload, endpoint, generation, started):
        """Poll the SAME Task 2 Modal job indefinitely until done or failed."""
        headers = get_task2_api_headers()
        last_status = "queued"

        while True:
            with self.task2_polling_lock:
                if (
                    generation != self.task2_poll_generation
                    or not self.task2_polling_active
                    or self.task2_job_id != job_id
                ):
                    return

            try:
                response = requests.get(
                    f"{endpoint}/result/{job_id}",
                    headers=headers,
                    timeout=TASK2_HTTP_TIMEOUT_SECONDS,
                    allow_redirects=True,
                )
                if response.status_code in (502, 503, 504):
                    raise requests.ConnectionError(
                        f"Temporary Task 2 Modal HTTP {response.status_code}"
                    )
                if response.status_code not in (200, 202):
                    response.raise_for_status()
                data = response.json()
            except Exception as exc:
                if self.is_temporary_poll_error(exc):
                    last_status = "temporarily unavailable"
                    self.save_latest_task2_job(
                        job_id=job_id,
                        api_url=endpoint,
                        status=last_status,
                        payload=payload,
                    )
                    self.root.after(
                        0,
                        lambda: (
                            self.set_api_status(
                                "Task 2 Modal web connection interrupted; checking the same job again..."
                            ),
                            self.show_task2_feedback_window(
                                "Task 2 Modal web connection was temporarily interrupted.\n\n"
                                f"Job ID: {job_id}\n\n"
                                "The same job ID will be checked again; the essay is NOT resubmitted."
                            ),
                        ),
                    )
                    time.sleep(TASK2_POLL_INTERVAL_SECONDS)
                    continue

                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="failed",
                    elapsed=time.time() - started,
                    server_response=self.error_response_from_exception(exc),
                )
                self.root.after(
                    0,
                    lambda: self._show_task2_modal_error(
                        self.format_task2_modal_error(exc),
                        saved_response,
                        generation,
                        mark_finished=True,
                    ),
                )
                return

            if not isinstance(data, dict):
                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="failed",
                    elapsed=time.time() - started,
                    server_response={"result": data},
                )
                self.root.after(
                    0,
                    lambda: self._show_task2_modal_error(
                        "[Invalid Task 2 Modal response]\nResult is not a JSON object.",
                        saved_response,
                        generation,
                        mark_finished=True,
                    ),
                )
                return

            status = str(data.get("status", "")).strip().lower()
            if response.status_code == 202 or status in ("queued", "running"):
                last_status = status or "running"
                self.save_latest_task2_job(
                    job_id=job_id,
                    api_url=endpoint,
                    status=last_status,
                    payload=payload,
                )
                status_text = (
                    "Task 2 Modal pipeline queued; waiting to start..."
                    if last_status == "queued"
                    else "Modal is processing Task 2 (LoRA Stage 1 + server-side Ollama Stage 2)..."
                )
                self.root.after(
                    0,
                    lambda text=status_text: (
                        self.set_api_status(text),
                        self.show_task2_feedback_window(f"{text}\n\nJob ID: {job_id}"),
                    ),
                )
                time.sleep(TASK2_POLL_INTERVAL_SECONDS)
                continue

            if status == "failed" or data.get("ok") is False:
                error_text = str(data.get("error") or "The Task 2 Modal pipeline failed.")
                self.save_latest_task2_job(job_id, endpoint, "failed", payload)
                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="failed",
                    elapsed=time.time() - started,
                    server_response=data,
                )
                self.root.after(
                    0,
                    lambda: self._show_task2_modal_error(
                        "[Task 2 Modal evaluation failed]\n" + error_text,
                        saved_response,
                        generation,
                        mark_finished=True,
                    ),
                )
                return

            if status == "done":
                feedback = str(data.get("evaluation") or data.get("model_output") or "").strip()
                if not feedback:
                    saved_response = self.build_task2_saved_response(
                        payload=payload,
                        api_url=endpoint,
                        job_id=job_id,
                        status="failed",
                        elapsed=time.time() - started,
                        server_response=data,
                    )
                    self.root.after(
                        0,
                        lambda: self._show_task2_modal_error(
                            "[Invalid Task 2 Modal response]\nModal returned an empty Stage 1 evaluation.",
                            saved_response,
                            generation,
                            mark_finished=True,
                        ),
                    )
                    return

                self.save_latest_task2_job(job_id, endpoint, "done", payload)
                detailed_report = data.get("detailed_report")
                stage2_error = str(data.get("stage2_error") or "").strip()

                if isinstance(detailed_report, dict):
                    try:
                        full_response = self._save_task2_server_stage2_report(
                            payload=payload,
                            stage1_output=feedback,
                            detailed_report=detailed_report,
                            modal_response=data,
                            endpoint=endpoint,
                            job_id=job_id,
                            started=started,
                        )
                    except Exception as exc:
                        full_response = self.build_task2_saved_response(
                            payload=payload,
                            api_url=endpoint,
                            job_id=job_id,
                            status="modal_done_stage2_save_failed",
                            elapsed=time.time() - started,
                            server_response=data,
                        )
                        full_response["stage1_evaluation"] = feedback
                        full_response["detailed_report"] = detailed_report
                        full_response["stage2_error"] = (
                            "Stage 2 completed on Modal/Ollama Cloud, but the local report "
                            f"could not be saved: {type(exc).__name__}: {exc}"
                        )
                        self.root.after(
                            0,
                            lambda error=full_response["stage2_error"], saved=full_response:
                                self._show_task2_modal_stage2_error(
                                    feedback, error, saved, generation
                                ),
                        )
                        return

                    self.root.after(
                        0,
                        lambda saved=full_response: self._show_task2_modal_pipeline_result(
                            feedback, saved, generation
                        ),
                    )
                    return

                if stage2_error:
                    full_response = self.build_task2_saved_response(
                        payload=payload,
                        api_url=endpoint,
                        job_id=job_id,
                        status="modal_done_stage2_failed",
                        elapsed=time.time() - started,
                        server_response=data,
                    )
                    full_response["stage1_evaluation"] = feedback
                    full_response["detailed_report"] = None
                    full_response["stage2_error"] = stage2_error
                    self.root.after(
                        0,
                        lambda error=stage2_error, saved=full_response:
                            self._show_task2_modal_stage2_error(
                                feedback, error, saved, generation
                            ),
                    )
                    return

                full_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=endpoint,
                    job_id=job_id,
                    status="modal_done_stage2_missing",
                    elapsed=time.time() - started,
                    server_response=data,
                )
                self.root.after(
                    0,
                    lambda saved=full_response: self._show_task2_modal_stage2_error(
                        feedback,
                        "Modal returned Stage 1 but no Stage 2 report or Stage 2 error.",
                        saved,
                        generation,
                    ),
                )
                return

            saved_response = self.build_task2_saved_response(
                payload=payload,
                api_url=endpoint,
                job_id=job_id,
                status="failed",
                elapsed=time.time() - started,
                server_response=data,
            )
            self.root.after(
                0,
                lambda: self._show_task2_modal_error(
                    f"[Unexpected Task 2 Modal status]\n{status or '(missing)'}",
                    saved_response,
                    generation,
                    mark_finished=True,
                ),
            )
            return

    def _mark_task2_polling_finished(self, generation):
        with self.task2_polling_lock:
            if generation == self.task2_poll_generation:
                self.task2_polling_active = False
                self.task2_submit_in_progress = False

    def save_latest_task2_job(self, job_id, api_url, status, payload=None, submitted_at=None):
        out_dir = self.writing_output_dir
        out_dir.mkdir(exist_ok=True)
        existing = self.load_latest_task2_job() or {}
        data = {
            "job_id": job_id,
            "api_url": api_url,
            "submitted_at": submitted_at or existing.get("submitted_at") or datetime.now(timezone.utc).isoformat(),
            "status": status,
            "book": "Cambridge 16",
            "test": self.current_test.get("name", "").replace("Cambridge IELTS 16 ", ""),
            "task": "task2",
        }
        if payload:
            data.update(
                {
                    "topic": payload.get("topic", ""),
                    "subject": payload.get("subject", ""),
                    "student_answer": payload.get("content", ""),
                }
            )
        (out_dir / "latest_task2_job.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def load_latest_task2_job(self):
        path = self.writing_output_dir / "latest_task2_job.json"
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None

    def format_task2_modal_error(self, exc):
        if isinstance(exc, requests.Timeout):
            return (
                "[Task 2 Modal request timeout]\n"
                "A short submit/poll request timed out. The long model job is separate."
            )
        if isinstance(exc, (requests.ConnectionError, RemoteDisconnected)):
            return (
                "[Task 2 Modal connection problem]\n"
                "The short web request failed. If a job ID already exists, the same job can be polled again."
            )
        if isinstance(exc, requests.HTTPError):
            response = exc.response
            status = response.status_code if response is not None else None
            detail = response.text.strip() if response is not None else str(exc)
            if status == 404:
                return (
                    "[Task 2 Modal endpoint/job not found]\n"
                    "Check DEFAULT_TASK2_API_URL and redeploy modal_task2_api.py.\n\n" + detail
                )
            if status == 422:
                return f"[Invalid Task 2 payload]\nModal returned HTTP 422.\n\n{detail}"
            return f"[Task 2 Modal returned an error]\nHTTP {status}\n\n{detail}"
        return f"[Task 2 Modal error]\n{type(exc).__name__}: {exc}"

    def build_task2_saved_response(self, payload, api_url, job_id, status, elapsed, server_response):
        return {
            "topic": payload.get("topic", ""),
            "subject": payload.get("subject", ""),
            "student_answer": payload.get("content", ""),
            "api_url": api_url,
            "job_id": job_id,
            "status": status,
            "elapsed_seconds": round(elapsed, 2),
            "server_response": server_response,
        }

    def _save_task2_server_stage2_report(
        self, payload, stage1_output, detailed_report, modal_response, endpoint, job_id, started
    ):
        """Save Task 2 server-side Ollama output locally as JSON and DOCX."""
        from docx import Document

        out_dir = self.writing_output_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        json_path = out_dir / "latest_task2_detailed_report.json"
        docx_path = out_dir / "latest_task2_detailed_report.docx"

        combined = {
            "task_type": "Academic Writing Task 2",
            "topic": payload.get("topic", ""),
            "subject": payload.get("subject", ""),
            "student_essay": payload.get("content", ""),
            "stage1_evaluation": stage1_output,
            "detailed_report": detailed_report,
            "stage2_provider": modal_response.get("stage2_provider", "Ollama Cloud"),
            "stage2_model": modal_response.get("stage2_model", "gpt-oss:120b"),
        }
        json_path.write_text(
            json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        doc = Document()
        doc.add_heading(str(detailed_report.get("report_title") or "IELTS Writing Task 2 Detailed Report"), 0)
        doc.add_heading("Task 2 Question", level=1)
        doc.add_paragraph(payload.get("subject", ""))
        doc.add_heading("Student Essay", level=1)
        doc.add_paragraph(payload.get("content", ""))
        doc.add_heading("Authoritative Stage 1 Evaluation", level=1)
        doc.add_paragraph(stage1_output)

        simple = detailed_report.get("simple_explanation")
        if isinstance(simple, dict):
            doc.add_heading("Simple Explanation", level=1)
            labels = {
                "task_response": "Task Response",
                "coherence_and_cohesion": "Coherence and Cohesion",
                "lexical_resource": "Lexical Resource",
                "grammatical_range_and_accuracy": "Grammatical Range and Accuracy",
            }
            for key, label in labels.items():
                if simple.get(key):
                    doc.add_heading(label, level=2)
                    doc.add_paragraph(str(simple[key]))

        if detailed_report.get("corrected_essay"):
            doc.add_heading("Corrected Essay", level=1)
            doc.add_paragraph(str(detailed_report["corrected_essay"]))

        sentence_analysis = detailed_report.get("sentence_analysis")
        if isinstance(sentence_analysis, list) and sentence_analysis:
            doc.add_heading("Sentence Analysis", level=1)
            for item in sentence_analysis:
                if not isinstance(item, dict):
                    continue
                number = item.get("sentence_number", "")
                doc.add_heading(f"Sentence {number}", level=2)
                if item.get("original_sentence"):
                    doc.add_paragraph("Original: " + str(item["original_sentence"]))
                problems = item.get("problems")
                if isinstance(problems, list):
                    for problem in problems:
                        doc.add_paragraph(str(problem), style="List Bullet")
                if item.get("correction"):
                    doc.add_paragraph("Correction: " + str(item["correction"]))
                if item.get("why_better"):
                    doc.add_paragraph("Why better: " + str(item["why_better"]))

        biggest = detailed_report.get("biggest_score_reducing_mistakes")
        if isinstance(biggest, list) and biggest:
            doc.add_heading("Biggest Score-Reducing Mistakes", level=1)
            for item in biggest:
                if isinstance(item, dict):
                    text = str(item.get("mistake") or "")
                    why = str(item.get("why_it_hurt") or "")
                    doc.add_paragraph((text + (" — " + why if why else "")).strip(), style="List Bullet")

        if detailed_report.get("improved_full_essay"):
            doc.add_heading("Improved Full Essay", level=1)
            doc.add_paragraph(str(detailed_report["improved_full_essay"]))

        advice = detailed_report.get("practical_advice")
        if isinstance(advice, list) and advice:
            doc.add_heading("Practical Advice", level=1)
            for item in advice:
                doc.add_paragraph(str(item), style="List Bullet")

        doc.save(docx_path)

        full_response = self.build_task2_saved_response(
            payload=payload,
            api_url=endpoint,
            job_id=job_id,
            status="done",
            elapsed=time.time() - started,
            server_response=modal_response,
        )
        full_response.update(combined)
        full_response["report_json_path"] = str(json_path)
        full_response["report_docx_path"] = str(docx_path)
        return full_response

    def _show_task2_modal_pipeline_result(self, stage1_output, full_response, generation):
        self._mark_task2_polling_finished(generation)
        self.set_api_status("Task 2 Modal Stage 1 and server-side Ollama Stage 2 completed.")
        display = (
            stage1_output
            + "\n\nStage 2 detailed Task 2 report created.\n\n"
            + f"JSON: {full_response['report_json_path']}\n"
            + f"Word: {full_response['report_docx_path']}"
        )
        self.show_task2_feedback_window(display)
        self.save_task2_feedback_files(stage1_output, full_response)
        if self.submit_button is not None:
            self.submit_button.config(state="normal")

    def _show_task2_modal_stage2_error(self, stage1_output, error, full_response, generation):
        self._mark_task2_polling_finished(generation)
        self.set_api_status("Task 2 Modal evaluation completed; Stage 2 report failed.")
        self.show_task2_feedback_window(
            stage1_output
            + "\n\n[Task 2 Stage 2 report error]\n"
            + error
            + "\n\nThe Task 2 Stage 1 evaluation above was preserved unchanged."
        )
        self.save_task2_feedback_files(stage1_output, full_response)
        if self.submit_button is not None:
            self.submit_button.config(state="normal")

    def _show_task2_modal_error(self, message, full_response, generation, mark_finished=False):
        if mark_finished:
            self._mark_task2_polling_finished(generation)
        self.set_api_status("Task 2 Modal evaluation failed.")
        self.show_task2_feedback_window(message)
        self.save_task2_feedback_files(message, full_response)
        if mark_finished and self.submit_button is not None:
            self.submit_button.config(state="normal")

    def show_task2_feedback_window(self, text):
        if self.task2_feedback_window is None or not self.task2_feedback_window.winfo_exists():
            self.task2_feedback_window = tk.Toplevel(self.root)
            self.task2_feedback_window.title("Task 2 Modal Model Feedback")
            self.task2_feedback_window.geometry("850x650")
            self.task2_feedback_window.configure(bg="white")
            self.task2_feedback_text = tk.Text(
                self.task2_feedback_window,
                wrap="word",
                font=("Arial", 11),
                bg="#f7f7f7",
                fg="black",
            )
            self.task2_feedback_text.pack(fill="both", expand=True, padx=12, pady=12)

        self.task2_feedback_text.config(state="normal")
        self.task2_feedback_text.delete("1.0", "end")
        self.task2_feedback_text.insert("1.0", text)
        self.task2_feedback_text.config(state="disabled")
        self.task2_feedback_window.lift()

    def save_task2_feedback_files(self, model_output, full_response):
        out_dir = self.writing_output_dir
        out_dir.mkdir(exist_ok=True)
        (out_dir / "latest_task2_feedback.txt").write_text(model_output, encoding="utf-8")
        (out_dir / "latest_task2_response.json").write_text(
            json.dumps(full_response, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    from pathlib import Path as _IELTSAuthPath
    import sys as _ielts_auth_sys
    for _ielts_auth_parent in (_IELTSAuthPath(__file__).resolve().parent, *_IELTSAuthPath(__file__).resolve().parents):
        if (_ielts_auth_parent / "auth_portal").is_dir():
            _ielts_auth_sys.path.insert(0, str(_ielts_auth_parent))
            break
    from auth_portal.entrypoint_gate import guard_entrypoint as _ielts_guard_entrypoint
    if _ielts_guard_entrypoint(entrypoint=__file__) is None:
        raise SystemExit
    IELTSWritingSimulator(default_book="Cambridge_16").run()
