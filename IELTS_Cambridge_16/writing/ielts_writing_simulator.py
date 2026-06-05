import json
import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from PIL import Image, ImageTk

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "tests_data.json"
APP_TITLE = "IELTS Cambridge 16 Writing"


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
            text="Choose Cambridge book",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#14213d",
        ).pack(pady=(95, 25))

        for key in self.data:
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
        self.answer_box.bind("<KeyPress>", self.prepare_answer_entry)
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
            self.loaded_photo = ImageTk.PhotoImage(img, master=self.root)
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

    def prepare_answer_entry(self, event=None):
        if self.finished:
            return

        if self.placeholder_active.get(self.active_task, True):
            self.answer_box.delete("1.0", "end")
            self.answer_box.config(fg="black")
            self.placeholder_active[self.active_task] = False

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
                f"Part 1 Word Count: {part1_words}\nPart 2 Word Count: {part2_words}",
            )
        else:
            words = len(self.answers[self.active_task].split())
            messagebox.showinfo(
                "Submit",
                f"Submitted.\nTime left: {self.format_time(self.remaining_seconds)}\nWord Count: {words}",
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
