import json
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

# ----------------------------------------------------------------------
# Colab Writing Task 1 API settings
# ----------------------------------------------------------------------
# Keep your Colab writing API notebook running first. It must expose:
#   GET /health
#   POST /submit
#   GET /result/{job_id}
#
# Automatic/default connection, like the speaking app:
# - You do NOT need to type anything in the terminal.
# - The app uses DEFAULT_WRITING_API_URL below.
# - The app does NOT contact Colab at startup; it only calls Colab after
#   you press Submit.
#
# If ngrok gives you a different URL later, replace DEFAULT_WRITING_API_URL.
DEFAULT_WRITING_API_URL = "https://trickle-numerator-relock.ngrok-free.dev"
DEFAULT_WRITING_API_KEY = "writing123"

REQUEST_TIMEOUT_SECONDS = 15
POLL_INTERVAL_MS = 5000
MAX_JOB_WAIT_SECONDS = 1800

# ----------------------------------------------------------------------
# Colab Writing Task 2 API settings
# ----------------------------------------------------------------------
# Replace this with the current Task 2 ngrok base URL only.
# Do not include /health, /submit, /result, or /evaluate.
DEFAULT_TASK2_API_URL = "https://trickle-numerator-relock.ngrok-free.dev"
DEFAULT_TASK2_API_KEY = "writing123"

TASK2_REQUEST_TIMEOUT_SECONDS = 15
TASK2_POLL_INTERVAL_MS = 5000
TASK2_MAX_WAIT_SECONDS = 1800

FEEDBACK_RESPONSE_KEYS = (
    "model_output",
    "feedback",
    "evaluation",
    "result",
    "output",
    "response",
    "generated_text",
)


class ColabResponseError(RuntimeError):
    def __init__(self, message, server_response=None):
        super().__init__(message)
        self.server_response = server_response


class TemporaryColabUnavailable(RuntimeError):
    pass


def get_writing_api_config():
    base_url = DEFAULT_WRITING_API_URL.strip().rstrip("/")
    api_key = DEFAULT_WRITING_API_KEY.strip()
    return base_url, api_key


def get_writing_api_headers():
    _, api_key = get_writing_api_config()
    return {
        "x-api-key": api_key,
        "Content-Type": "application/json",
        "ngrok-skip-browser-warning": "true",
    }


def get_task2_api_config():
    base_url = DEFAULT_TASK2_API_URL.strip().rstrip("/")
    api_key = DEFAULT_TASK2_API_KEY.strip()
    return base_url, api_key


def get_task2_api_headers():
    _, api_key = get_task2_api_config()
    return {
        "x-api-key": api_key,
        "Content-Type": "application/json",
        "ngrok-skip-browser-warning": "true",
    }


class IELTSWritingSimulator:
    def __init__(self, default_book=None, default_test=None, default_mode=None, default_task=None):
        self.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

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
        self.answer_frame.pack(fill="both", expand=True)

        self.answer_box = tk.Text(
            self.answer_frame,
            font=("Arial", 12),
            wrap="word",
            bd=0,
            relief="flat",
            undo=True,
        )
        self.answer_box.pack(fill="both", expand=True)
        self.answer_box.bind("<FocusIn>", self.clear_placeholder)
        self.answer_box.bind("<FocusOut>", self.restore_placeholder)
        self.answer_box.bind("<KeyRelease>", self.update_word_count)

        bottom_row = tk.Frame(self.right, bg="white")
        bottom_row.pack(fill="x", pady=(8, 0))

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
        )
        self.submit_button.pack(side="right")

        self.api_status_label = tk.Label(
            self.right,
            text="Colab API: will run after Submit for Task 1",
            font=("Arial", 9, "italic"),
            bg="white",
            fg="#666666",
            anchor="w",
            justify="left",
        )
        self.api_status_label.pack(fill="x", pady=(6, 0))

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
        self.submit_button.config(state="disabled")
        messagebox.showinfo("Time is up", "Time is finished.")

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
            self.set_api_status("Task 1 answer is empty; Colab evaluation was not sent.")
            messagebox.showwarning("Empty answer", "Please type your Task 1 answer before submitting.")
            return

        if self.mode == "separate" and self.active_task == "task2" and not has_task2_answer:
            self.set_api_status("Task 2 essay is empty; Colab evaluation was not sent.")
            messagebox.showwarning("Empty answer", "Please type your Task 2 essay before submitting.")
            return

        if self.mode == "together" and not has_task1_answer and not has_task2_answer:
            self.set_api_status("No writing answers were submitted.")
            messagebox.showwarning("Empty answers", "Please type at least one writing answer before submitting.")
            return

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
                "Task 1 and Task 2 will now be sent to their Colab APIs when answers are present.",
            )
            if has_task1_answer:
                self.submit_task1_to_colab_after_submit()
            else:
                self.set_api_status("Task 1 answer is empty; Task 1 evaluation was not sent.")

            if has_task2_answer:
                self.submit_task2_to_colab_after_submit()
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
                self.submit_task1_to_colab_after_submit()
            else:
                self.submit_task2_to_colab_after_submit()

    # ------------------------------------------------------------------
    # Colab Writing Task 1 API integration
    # ------------------------------------------------------------------
    def set_api_status(self, text):
        if self.api_status_label is not None:
            try:
                self.api_status_label.config(text=text)
            except Exception:
                pass

    def get_task1_api_payload(self):
        """Build the exact Colab model input: topic, subject, image_description, content."""
        task = self.current_tasks["task1"]
        content = self.answers.get("task1", "").strip()
        subject = f"{task.get('text', '').strip()}\n\n{task.get('top_instruction', '').strip()}".strip()
        return {
            "topic": task.get("topic", "Task 1"),
            "subject": subject,
            "image_description": task.get("image_description", ""),
            "content": content,
        }

    def submit_task1_to_colab_after_submit(self):
        """Submit Task 1 after the user presses Submit, then poll by job ID."""
        payload = self.get_task1_api_payload()

        if not payload["content"]:
            self.set_api_status("Task 1 answer is empty; Colab evaluation was not sent.")
            self.submit_button.config(state="normal")
            return

        base_url, _ = get_writing_api_config()
        if not base_url:
            self.set_api_status("Colab API URL is empty. Replace DEFAULT_WRITING_API_URL in the Python file.")
            self.show_feedback_window(
                "Colab Writing API not configured.\n\n"
                "Replace DEFAULT_WRITING_API_URL near the top of ielts_writing_simulator.py "
                "with the current ngrok base URL, then restart this app."
            )
            self.submit_button.config(state="normal")
            return

        with self.task1_polling_lock:
            if self.task1_polling_active:
                self.set_api_status("A Task 1 evaluation is already in progress.")
                job_text = self.current_task1_job_id or "not assigned yet"
                self.show_feedback_window(
                    "A Task 1 evaluation is already in progress.\n\n"
                    f"Job ID: {job_text}"
                )
                return
            self.task1_polling_active = True
            self.current_task1_job_id = None
            self.task1_poll_started_at = time.time()

        self.submit_button.config(state="disabled")
        self.set_api_status("Checking Colab connection...")
        self.show_feedback_window(
            "Checking Colab connection...\n\n"
            "Your answer will be submitted once, then this app will poll the saved job."
        )

        thread = threading.Thread(
            target=self._submit_task1_with_colab_thread,
            args=(payload,),
            daemon=True,
        )
        thread.start()

    def resume_latest_task1_job(self):
        """Resume polling the last saved Task 1 job without resubmitting the essay."""
        latest_job = self.load_latest_task1_job()
        if not latest_job:
            self.set_api_status("No saved Task 1 job was found to resume.")
            return

        job_id = latest_job.get("job_id")
        api_url = latest_job.get("api_url") or get_writing_api_config()[0]
        if not job_id:
            self.set_api_status("Saved Task 1 job file does not contain a job ID.")
            return

        payload = {
            "topic": latest_job.get("topic", ""),
            "subject": latest_job.get("subject", ""),
            "image_description": latest_job.get("image_description", ""),
            "content": latest_job.get("student_answer", ""),
        }

        with self.task1_polling_lock:
            if self.task1_polling_active and self.current_task1_job_id == job_id:
                self.set_api_status("This Task 1 job is already being checked.")
                return
            self.task1_polling_active = True
            self.current_task1_job_id = job_id
            self.task1_poll_started_at = time.time()

        self.set_api_status("Resuming Task 1 job polling...")
        self.show_feedback_window(f"Resuming saved Task 1 job.\n\nJob ID: {job_id}")
        threading.Thread(
            target=self._poll_task1_job_thread,
            args=(job_id, payload, api_url),
            daemon=True,
        ).start()

    def _submit_task1_with_colab_thread(self, payload):
        """Call Colab /health and /submit without blocking Tkinter."""
        started = time.time()
        base_url, _ = get_writing_api_config()
        headers = get_writing_api_headers()

        try:
            # Health check happens here, after Submit, not before startup.
            health_response = requests.get(
                f"{base_url}/health",
                headers=headers,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            health_response.raise_for_status()

            self.root.after(
                0,
                lambda: self.set_api_status("Submitting your answer..."),
            )

            submit_response = requests.post(
                f"{base_url}/submit",
                headers=headers,
                json=payload,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            submit_response.raise_for_status()
            submit_data = self.extract_json_from_response(submit_response)
            job_id = submit_data.get("job_id") if isinstance(submit_data, dict) else None
            if not job_id:
                raise ColabResponseError("Colab /submit did not return a job_id.", submit_data)

            with self.task1_polling_lock:
                self.current_task1_job_id = job_id

            self.save_latest_task1_job(
                job_id=job_id,
                api_url=base_url,
                status="queued",
                payload=payload,
                submitted_at=datetime.now(timezone.utc).isoformat(),
            )

            self.root.after(
                0,
                lambda: (
                    self.set_api_status("Job queued."),
                    self.show_feedback_window(
                        "Task 1 answer submitted to Colab.\n\n"
                        f"Job ID: {job_id}\n\n"
                        "Job queued."
                    ),
                ),
            )

            self._poll_task1_job(job_id, payload, base_url, started)

        except Exception as exc:
            elapsed = time.time() - started
            message = self.format_colab_error(exc)
            server_response = getattr(exc, "server_response", None) or self.error_response_from_exception(exc)
            saved_response = self.build_saved_response(
                payload=payload,
                api_url=base_url,
                job_id=self.current_task1_job_id,
                status="failed",
                elapsed=elapsed,
                server_response=server_response,
            )
            self.root.after(0, lambda: self._show_colab_error(message, saved_response, mark_finished=True))

    def _poll_task1_job_thread(self, job_id, payload, api_url):
        self._poll_task1_job(job_id, payload, api_url, time.time())

    def _poll_task1_job(self, job_id, payload, base_url, started):
        headers = get_writing_api_headers()
        last_status = "queued"

        while time.time() - started < MAX_JOB_WAIT_SECONDS:
            with self.task1_polling_lock:
                if not self.task1_polling_active or self.current_task1_job_id != job_id:
                    return

            try:
                response = requests.get(
                    f"{base_url}/result/{job_id}",
                    headers=headers,
                    timeout=REQUEST_TIMEOUT_SECONDS,
                )
                if response.status_code in (502, 503, 504):
                    raise TemporaryColabUnavailable(f"Temporary HTTP {response.status_code}")
                response.raise_for_status()
                data = self.extract_json_from_response(response)
            except Exception as exc:
                if self.is_temporary_poll_error(exc):
                    self.root.after(
                        0,
                        lambda: (
                            self.set_api_status("Colab is temporarily unavailable. Retrying..."),
                            self.show_feedback_window(
                                "Colab is temporarily unavailable. Retrying...\n\n"
                                f"Job ID: {job_id}\n\n"
                                "The same job ID will be checked again; the essay will not be resubmitted."
                            ),
                        ),
                    )
                    self._sleep_between_polls()
                    continue
                raise

            if not isinstance(data, dict):
                raise ColabResponseError("Colab returned invalid JSON for this job.", data)

            status = str(data.get("status", "")).lower()
            if status in ("queued", "running"):
                last_status = status
                self.save_latest_task1_job(
                    job_id=job_id,
                    api_url=base_url,
                    status=status,
                    payload=payload,
                )
                status_text = "Job queued." if status == "queued" else "Model evaluation is running..."
                self.root.after(
                    0,
                    lambda status_text=status_text: (
                        self.set_api_status(status_text),
                        self.show_feedback_window(f"{status_text}\n\nJob ID: {job_id}"),
                    ),
                )
                self._sleep_between_polls()
                continue

            elapsed = time.time() - started
            if status == "done":
                feedback = self.extract_feedback_from_result(data)
                if not feedback.strip():
                    raise ColabResponseError("Colab returned an empty model output.", data)
                saved_response = self.build_saved_response(
                    payload=payload,
                    api_url=base_url,
                    job_id=job_id,
                    status="done",
                    elapsed=elapsed,
                    server_response=data,
                )
                self.save_latest_task1_job(
                    job_id=job_id,
                    api_url=base_url,
                    status="done",
                    payload=payload,
                )
                self.root.after(0, lambda: self._show_colab_result(feedback, saved_response))
                return

            if status == "failed":
                error_text = str(data.get("error") or "The Colab model job failed.")
                saved_response = self.build_saved_response(
                    payload=payload,
                    api_url=base_url,
                    job_id=job_id,
                    status="failed",
                    elapsed=elapsed,
                    server_response=data,
                )
                self.save_latest_task1_job(
                    job_id=job_id,
                    api_url=base_url,
                    status="failed",
                    payload=payload,
                )
                self.root.after(
                    0,
                    lambda: self._show_colab_error(
                        "[Evaluation failed]\n" + error_text,
                        saved_response,
                        mark_finished=True,
                    ),
                )
                return

            raise ColabResponseError(f"Unexpected job status from Colab: {status or '(missing)'}", data)

        elapsed = time.time() - started
        message = (
            "[Polling limit reached]\n"
            f"The job was still {last_status} after {MAX_JOB_WAIT_SECONDS} seconds.\n\n"
            f"Job ID: {job_id}\n\n"
            "The saved job ID was kept in writing_outputs/latest_task1_job.json so it can be checked later."
        )
        saved_response = self.build_saved_response(
            payload=payload,
            api_url=base_url,
            job_id=job_id,
            status="polling_limit_reached",
            elapsed=elapsed,
            server_response={"ok": True, "job_id": job_id, "status": last_status},
        )
        self.save_latest_task1_job(
            job_id=job_id,
            api_url=base_url,
            status=last_status,
            payload=payload,
        )
        self.root.after(0, lambda: self._show_colab_error(message, saved_response, mark_finished=True))

    def _sleep_between_polls(self):
        time.sleep(POLL_INTERVAL_MS / 1000)

    def extract_json_from_response(self, response):
        text = response.text.strip()
        try:
            return response.json()
        except ValueError:
            raise ColabResponseError("Colab returned invalid JSON.", {"raw_text": text})

    def extract_feedback_from_result(self, data):
        for key in FEEDBACK_RESPONSE_KEYS:
            value = data.get(key)
            if value is not None:
                if isinstance(value, (dict, list)):
                    return json.dumps(value, ensure_ascii=False, indent=2)
                return str(value)
        return ""

    def is_temporary_poll_error(self, exc):
        if isinstance(exc, (TemporaryColabUnavailable, requests.Timeout, requests.ConnectionError, RemoteDisconnected)):
            return True
        response = getattr(exc, "response", None)
        if response is not None and response.status_code in (502, 503, 504):
            return True
        return "RemoteDisconnected" in repr(exc)

    def _mark_task1_polling_finished(self):
        with self.task1_polling_lock:
            self.task1_polling_active = False

    def save_latest_task1_job(self, job_id, api_url, status, payload=None, submitted_at=None):
        out_dir = PROJECT_DIR / "writing_outputs"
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
        path = PROJECT_DIR / "writing_outputs" / "latest_task1_job.json"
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

    def format_colab_error(self, exc):
        if isinstance(exc, ColabResponseError):
            return (
                "[Colab returned an error]\n"
                + json.dumps(exc.server_response, ensure_ascii=False, indent=2)
            )

        if isinstance(exc, requests.Timeout):
            return (
                "[Colab request timeout]\n"
                f"A request took longer than {REQUEST_TIMEOUT_SECONDS} seconds. "
                "No long model-generation request is kept open; try submitting again if no job ID was saved."
            )

        if isinstance(exc, requests.ConnectionError):
            return (
                "[Colab URL unavailable]\n"
                "Could not reach the Colab/ngrok URL. Check that the Colab server is running "
                "and that DEFAULT_WRITING_API_URL is the current ngrok base URL."
            )

        if isinstance(exc, requests.HTTPError):
            response = exc.response
            status = response.status_code if response is not None else None
            detail = response.text.strip() if response is not None else str(exc)
            if status in (401, 403):
                return f"[Invalid API key]\nColab returned HTTP {status}.\n\n{detail}"
            if status == 404:
                return (
                    "[Endpoint missing]\n"
                    "Colab returned HTTP 404. This app expects GET /health, POST /submit, "
                    "and GET /result/{job_id} "
                    f"at {get_writing_api_config()[0]}.\n\n{detail}"
                )
            if status == 422:
                return f"[Invalid payload]\nColab returned HTTP 422.\n\n{detail}"
            if status in (502, 503, 504):
                return f"[Colab temporarily unavailable]\nHTTP {status}\n\n{detail}"
            return f"[Colab returned an error]\nHTTP {status}\n\n{detail}"

        if isinstance(exc, ValueError):
            return f"[Invalid JSON]\n{exc}"

        return f"[Error contacting Colab Writing API]\n{exc}"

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

    def _show_colab_result(self, model_output, full_response):
        self._mark_task1_polling_finished()
        self.set_api_status("Evaluation completed.")
        self.show_feedback_window(model_output)
        self.save_colab_feedback_files(model_output, full_response)

    def _show_colab_error(self, message, full_response, mark_finished=False):
        if mark_finished:
            self._mark_task1_polling_finished()
        status = full_response.get("status")
        self.set_api_status("Evaluation failed." if status == "failed" else "Colab API status changed. See feedback window.")
        self.show_feedback_window(message)
        self.save_colab_feedback_files(message, full_response)
        if mark_finished and self.submit_button is not None:
            self.submit_button.config(state="normal")

    def show_feedback_window(self, text):
        if self.feedback_window is None or not self.feedback_window.winfo_exists():
            self.feedback_window = tk.Toplevel(self.root)
            self.feedback_window.title("Task 1 Colab Model Feedback")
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

    def save_colab_feedback_files(self, model_output, full_response):
        out_dir = PROJECT_DIR / "writing_outputs"
        out_dir.mkdir(exist_ok=True)

        (out_dir / "latest_task1_feedback.txt").write_text(model_output, encoding="utf-8")
        (out_dir / "latest_task1_response.json").write_text(
            json.dumps(full_response, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Colab Writing Task 2 API integration
    # ------------------------------------------------------------------
    def get_task2_api_payload(self):
        """Build Task 2 input only from the local Task 2 text box answer."""
        task = self.current_tasks["task2"]
        subject = f"{task.get('text', '').strip()}\n\n{task.get('top_instruction', '').strip()}".strip()
        student_essay = self.answers.get("task2", "").strip()
        return {
            "topic": task.get("topic", "IELTS Academic Writing Task 2"),
            "subject": subject,
            "content": student_essay,
        }

    def submit_task2_to_colab_after_submit(self):
        """Submit Task 2 once, then poll the returned job ID."""
        payload = self.get_task2_api_payload()

        if not payload["content"]:
            self.set_api_status("Task 2 essay is empty; Colab evaluation was not sent.")
            messagebox.showwarning("Empty answer", "Please type your Task 2 essay before submitting.")
            if self.submit_button is not None:
                self.submit_button.config(state="normal")
            return

        base_url, _ = get_task2_api_config()
        if not base_url or base_url == "PASTE_CURRENT_TASK2_NGROK_BASE_URL_HERE":
            self.set_api_status("Task 2 Colab API URL is not configured.")
            self.show_task2_feedback_window(
                "Task 2 Colab API not configured.\n\n"
                "Paste the current Task 2 ngrok base URL into DEFAULT_TASK2_API_URL "
                "near the top of ielts_writing_simulator.py, then restart this app."
            )
            if self.submit_button is not None:
                self.submit_button.config(state="normal")
            return

        with self.task2_polling_lock:
            if self.task2_submit_in_progress or self.task2_polling_active:
                self.set_api_status("A Task 2 evaluation is already in progress.")
                job_text = self.task2_job_id or "not assigned yet"
                self.show_task2_feedback_window(
                    "A Task 2 evaluation is already in progress.\n\n"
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
        self.set_api_status("Checking the Task 2 Colab connection...")
        self.show_task2_feedback_window(
            "Checking the Task 2 Colab connection...\n\n"
            "Your Task 2 essay will be submitted once, then this app will poll the saved job."
        )

        threading.Thread(
            target=self._submit_task2_with_colab_thread,
            args=(payload, generation),
            daemon=True,
        ).start()

    def resume_latest_task2_job(self):
        """Resume polling a saved Task 2 job without resubmitting the essay."""
        latest_job = self.load_latest_task2_job()
        if not latest_job:
            self.set_api_status("No saved Task 2 job was found to resume.")
            return

        status = str(latest_job.get("status", "")).lower()
        resumable_statuses = {"queued", "running", "temporarily unavailable", "waiting-limit reached"}
        if status not in resumable_statuses:
            self.set_api_status(f"Saved Task 2 job status is not resumable: {status or '(missing)'}.")
            return

        job_id = latest_job.get("job_id")
        api_url = latest_job.get("api_url") or get_task2_api_config()[0]
        if not job_id:
            self.set_api_status("Saved Task 2 job file does not contain a job ID.")
            return

        payload = {
            "topic": latest_job.get("topic", ""),
            "subject": latest_job.get("subject", ""),
            "content": latest_job.get("student_answer", ""),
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

        self.set_api_status("Resuming Task 2 job polling...")
        self.show_task2_feedback_window(f"Resuming saved Task 2 job.\n\nJob ID: {job_id}")
        threading.Thread(
            target=self._poll_task2_job_thread,
            args=(job_id, payload, api_url, generation),
            daemon=True,
        ).start()

    def _submit_task2_with_colab_thread(self, payload, generation):
        """Call Task 2 /health and /submit without blocking Tkinter."""
        started = time.time()
        base_url, _ = get_task2_api_config()
        headers = get_task2_api_headers()

        try:
            health_response = requests.get(
                f"{base_url}/health",
                headers=headers,
                timeout=TASK2_REQUEST_TIMEOUT_SECONDS,
            )
            health_response.raise_for_status()

            self.root.after(0, lambda: self.set_api_status("Submitting your Task 2 essay..."))

            submit_response = requests.post(
                f"{base_url}/submit",
                headers=headers,
                json=payload,
                timeout=TASK2_REQUEST_TIMEOUT_SECONDS,
            )
            submit_response.raise_for_status()
            submit_data = self.extract_json_from_response(submit_response)
            job_id = submit_data.get("job_id") if isinstance(submit_data, dict) else None
            if not job_id:
                raise ColabResponseError("Task 2 /submit did not return a job_id.", submit_data)

            with self.task2_polling_lock:
                if generation != self.task2_poll_generation:
                    return
                self.task2_job_id = job_id
                self.task2_submit_in_progress = False

            submitted_at = datetime.now(timezone.utc).isoformat()
            self.save_latest_task2_job(
                job_id=job_id,
                api_url=base_url,
                status="queued",
                payload=payload,
                submitted_at=submitted_at,
            )

            self.root.after(
                0,
                lambda: (
                    self.set_api_status("Task 2 job queued."),
                    self.show_task2_feedback_window(
                        "Task 2 essay submitted successfully.\n\n"
                        f"Job ID: {job_id}\n\n"
                        "The model is evaluating the essay. This window will update automatically."
                    ),
                ),
            )

            self._poll_task2_job(job_id, payload, base_url, generation, started)

        except Exception as exc:
            elapsed = time.time() - started
            message = self.format_task2_colab_error(exc)
            server_response = getattr(exc, "server_response", None) or self.error_response_from_exception(exc)
            saved_response = self.build_task2_saved_response(
                payload=payload,
                api_url=base_url,
                job_id=self.task2_job_id,
                status="failed",
                elapsed=elapsed,
                server_response=server_response,
            )
            self.root.after(
                0,
                lambda: self._show_task2_colab_error(message, saved_response, generation, mark_finished=True),
            )

    def _poll_task2_job_thread(self, job_id, payload, api_url, generation):
        self._poll_task2_job(job_id, payload, api_url, generation, time.time())

    def _poll_task2_job(self, job_id, payload, base_url, generation, started):
        headers = get_task2_api_headers()
        last_status = "queued"

        while time.time() - started < TASK2_MAX_WAIT_SECONDS:
            with self.task2_polling_lock:
                if (
                    generation != self.task2_poll_generation
                    or not self.task2_polling_active
                    or self.task2_job_id != job_id
                ):
                    return

            try:
                response = requests.get(
                    f"{base_url}/result/{job_id}",
                    headers=headers,
                    timeout=TASK2_REQUEST_TIMEOUT_SECONDS,
                )
                if response.status_code in (502, 503, 504):
                    raise TemporaryColabUnavailable(f"Temporary HTTP {response.status_code}")
                response.raise_for_status()
                data = self.extract_json_from_response(response)
            except Exception as exc:
                if self.is_temporary_poll_error(exc):
                    last_status = "temporarily unavailable"
                    self.save_latest_task2_job(
                        job_id=job_id,
                        api_url=base_url,
                        status="temporarily unavailable",
                        payload=payload,
                    )
                    self.root.after(
                        0,
                        lambda: (
                            self.set_api_status("Task 2 Colab is temporarily unavailable. Retrying..."),
                            self.show_task2_feedback_window(
                                "Task 2 Colab is temporarily unavailable. Retrying...\n\n"
                                f"Job ID: {job_id}\n\n"
                                "The same job ID will be checked again; the essay will not be resubmitted."
                            ),
                        ),
                    )
                    time.sleep(TASK2_POLL_INTERVAL_MS / 1000)
                    continue

                elapsed = time.time() - started
                message = self.format_task2_colab_error(exc)
                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=base_url,
                    job_id=job_id,
                    status="failed",
                    elapsed=elapsed,
                    server_response=getattr(exc, "server_response", None) or self.error_response_from_exception(exc),
                )
                self.save_latest_task2_job(
                    job_id=job_id,
                    api_url=base_url,
                    status="failed",
                    payload=payload,
                )
                self.root.after(
                    0,
                    lambda: self._show_task2_colab_error(message, saved_response, generation, mark_finished=True),
                )
                return

            if not isinstance(data, dict):
                data = {"raw_response": data}
                elapsed = time.time() - started
                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=base_url,
                    job_id=job_id,
                    status="failed",
                    elapsed=elapsed,
                    server_response=data,
                )
                self.save_latest_task2_job(job_id, base_url, "failed", payload)
                self.root.after(
                    0,
                    lambda: self._show_task2_colab_error(
                        "[Task 2 evaluation failed]\nColab returned invalid JSON for this job.",
                        saved_response,
                        generation,
                        mark_finished=True,
                    ),
                )
                return

            status = str(data.get("status", "")).lower()
            if status in ("queued", "running"):
                last_status = status
                self.save_latest_task2_job(
                    job_id=job_id,
                    api_url=base_url,
                    status=status,
                    payload=payload,
                )
                status_text = "Task 2 job queued." if status == "queued" else "Task 2 evaluation is running..."
                self.root.after(
                    0,
                    lambda status_text=status_text: (
                        self.set_api_status(status_text),
                        self.show_task2_feedback_window(f"{status_text}\n\nJob ID: {job_id}"),
                    ),
                )
                time.sleep(TASK2_POLL_INTERVAL_MS / 1000)
                continue

            elapsed = time.time() - started
            if status == "done":
                feedback = str(data.get("model_output") or "")
                if not feedback.strip():
                    saved_response = self.build_task2_saved_response(
                        payload=payload,
                        api_url=base_url,
                        job_id=job_id,
                        status="failed",
                        elapsed=elapsed,
                        server_response=data,
                    )
                    self.save_latest_task2_job(job_id, base_url, "failed", payload)
                    self.root.after(
                        0,
                        lambda: self._show_task2_colab_error(
                            "[Task 2 evaluation failed]\nColab returned an empty model output.",
                            saved_response,
                            generation,
                            mark_finished=True,
                        ),
                    )
                    return

                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=base_url,
                    job_id=job_id,
                    status="done",
                    elapsed=elapsed,
                    server_response=data,
                )
                self.save_latest_task2_job(job_id, base_url, "done", payload)
                self.root.after(0, lambda: self._show_task2_colab_result(feedback, saved_response, generation))
                return

            if status in ("failed", "cancelled"):
                error_text = str(data.get("error") or f"The Task 2 Colab job was {status}.")
                saved_response = self.build_task2_saved_response(
                    payload=payload,
                    api_url=base_url,
                    job_id=job_id,
                    status=status,
                    elapsed=elapsed,
                    server_response=data,
                )
                self.save_latest_task2_job(job_id, base_url, status, payload)
                self.root.after(
                    0,
                    lambda: self._show_task2_colab_error(
                        "[Task 2 evaluation failed]\n" + error_text,
                        saved_response,
                        generation,
                        mark_finished=True,
                    ),
                )
                return

            saved_response = self.build_task2_saved_response(
                payload=payload,
                api_url=base_url,
                job_id=job_id,
                status="failed",
                elapsed=elapsed,
                server_response=data,
            )
            self.save_latest_task2_job(job_id, base_url, "failed", payload)
            self.root.after(
                0,
                lambda: self._show_task2_colab_error(
                    f"[Task 2 evaluation failed]\nUnexpected job status from Colab: {status or '(missing)'}",
                    saved_response,
                    generation,
                    mark_finished=True,
                ),
            )
            return

        elapsed = time.time() - started
        message = (
            "Task 2 wait limit reached. You can resume checking this job later.\n\n"
            f"Job ID: {job_id}\n\n"
            "The saved job ID was kept in writing_outputs/latest_task2_job.json."
        )
        saved_response = self.build_task2_saved_response(
            payload=payload,
            api_url=base_url,
            job_id=job_id,
            status="waiting-limit reached",
            elapsed=elapsed,
            server_response={"ok": True, "job_id": job_id, "status": last_status},
        )
        self.save_latest_task2_job(job_id, base_url, "waiting-limit reached", payload)
        self.root.after(
            0,
            lambda: self._show_task2_colab_error(message, saved_response, generation, mark_finished=True),
        )

    def _mark_task2_polling_finished(self, generation):
        with self.task2_polling_lock:
            if generation == self.task2_poll_generation:
                self.task2_polling_active = False
                self.task2_submit_in_progress = False

    def save_latest_task2_job(self, job_id, api_url, status, payload=None, submitted_at=None):
        out_dir = PROJECT_DIR / "writing_outputs"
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
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_latest_task2_job(self):
        path = PROJECT_DIR / "writing_outputs" / "latest_task2_job.json"
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None

    def format_task2_colab_error(self, exc):
        if isinstance(exc, ColabResponseError):
            return "[Task 2 Colab returned an error]\n" + json.dumps(exc.server_response, ensure_ascii=False, indent=2)

        if isinstance(exc, requests.Timeout):
            return (
                "[Task 2 request timeout]\n"
                f"A request took longer than {TASK2_REQUEST_TIMEOUT_SECONDS} seconds. "
                "No long model-generation request is kept open."
            )

        if isinstance(exc, requests.ConnectionError):
            return (
                "[Task 2 Colab URL unavailable]\n"
                "Could not reach the Task 2 Colab/ngrok URL. Check that the server is running "
                "and DEFAULT_TASK2_API_URL is the current ngrok base URL."
            )

        if isinstance(exc, requests.HTTPError):
            response = exc.response
            status = response.status_code if response is not None else None
            detail = response.text.strip() if response is not None else str(exc)
            if status in (401, 403):
                return "Invalid Task 2 API key."
            if status == 404:
                return (
                    "[Task 2 job not found]\n"
                    "The current Task 2 server cannot find the saved job ID. "
                    "The essay was not resubmitted automatically.\n\n"
                    f"{detail}"
                )
            if status == 422:
                return f"[Task 2 validation error]\nColab returned HTTP 422.\n\n{detail}"
            if status in (502, 503, 504):
                return "Task 2 Colab is temporarily unavailable. Retrying..."
            return f"[Task 2 Colab returned an error]\nHTTP {status}\n\n{detail}"

        return f"[Task 2 Colab error]\n{exc}"

    def build_task2_saved_response(self, payload, api_url, job_id, status, elapsed, server_response):
        return {
            "topic": payload["topic"],
            "subject": payload["subject"],
            "student_answer": payload["content"],
            "api_url": api_url,
            "job_id": job_id,
            "status": status,
            "elapsed_seconds": round(elapsed, 2),
            "server_response": server_response,
        }

    def _show_task2_colab_result(self, model_output, full_response, generation):
        self._mark_task2_polling_finished(generation)
        self.set_api_status("Task 2 evaluation completed.")
        self.show_task2_feedback_window(model_output)
        self.save_task2_feedback_files(model_output, full_response)

    def _show_task2_colab_error(self, message, full_response, generation, mark_finished=False):
        if mark_finished:
            self._mark_task2_polling_finished(generation)
        status = full_response.get("status")
        if status == "failed":
            self.set_api_status("Task 2 evaluation failed.")
        else:
            self.set_api_status("Task 2 Colab status changed. See feedback window.")
        self.show_task2_feedback_window(message)
        self.save_task2_feedback_files(message, full_response)
        if mark_finished and self.submit_button is not None:
            self.submit_button.config(state="normal")

    def show_task2_feedback_window(self, text):
        if self.task2_feedback_window is None or not self.task2_feedback_window.winfo_exists():
            self.task2_feedback_window = tk.Toplevel(self.root)
            self.task2_feedback_window.title("Task 2 Colab Model Feedback")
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
        out_dir = PROJECT_DIR / "writing_outputs"
        out_dir.mkdir(exist_ok=True)

        (out_dir / "latest_task2_feedback.txt").write_text(model_output, encoding="utf-8")
        (out_dir / "latest_task2_response.json").write_text(
            json.dumps(full_response, ensure_ascii=False, indent=2),
            encoding="utf-8",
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
