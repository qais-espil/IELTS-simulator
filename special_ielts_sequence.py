"""
Run one fixed IELTS exam sequence:

1. Cambridge IELTS 17 Listening Test 4
2. Cambridge IELTS 17 Reading Test 4
3. Cambridge IELTS 18 Writing Test 2, Task 1 + Task 2 together

Speaking is intentionally not included.
"""

from __future__ import annotations

import importlib.util
import sys
from collections import Counter
from pathlib import Path
from types import ModuleType


BASE_DIR = Path(__file__).resolve().parent

TEST_SEQUENCE = (
    {
        "label": "Cambridge IELTS 17 Listening Test 4",
        "path": BASE_DIR
        / "IELTS_Cambridge_17"
        / "listening"
        / "cambridge-ielts-17-listening-test-4-exam-audio-fixed.py",
        "kind": "listening",
    },
    {
        "label": "Cambridge IELTS 17 Reading Test 4",
        "path": BASE_DIR
        / "IELTS_Cambridge_17"
        / "reading"
        / "cambridge-ielts-17-academic-reading-test-4-fixed.py",
        "kind": "reading",
    },
    {
        "label": "Cambridge IELTS 18 Writing Test 2 (Task 1 + Task 2)",
        "path": BASE_DIR
        / "IELTS_Cambridge_18_Writing_image_fixed"
        / "IELTS_Cambridge_18_Writing_image_fixed"
        / "ielts_writing_simulator.py",
        "kind": "writing",
        "book": "Cambridge_18",
        "test": "test_2",
        "mode": "together",
        "task": "task1",
    },
)


def load_module(path: Path, name: str) -> ModuleType:
    if not path.exists():
        raise FileNotFoundError(f"Required test file was not found: {path}")

    module_dir = str(path.parent)
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)

    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def quiet_info(title: str, message: str) -> str:
    print(f"\n[{title}]\n{message}\n", flush=True)
    return "ok"


def correct_text(correct: object) -> str:
    if isinstance(correct, (list, tuple, set)):
        return " / ".join(str(item) for item in correct)
    return str(correct)


def show_results_dialog(app: object, module: ModuleType, title: str, message: str) -> None:
    """Show a scrollable modal result window before the sequence advances."""
    print(f"\n[{title}]\n{message}\n", flush=True)

    dialog = module.tk.Toplevel(app)
    dialog.title(title)
    dialog.geometry("760x560")
    dialog.minsize(520, 360)
    dialog.transient(app)
    dialog.grab_set()

    frame = module.ttk.Frame(dialog, padding=12)
    frame.pack(fill="both", expand=True)

    text_frame = module.ttk.Frame(frame)
    text_frame.pack(fill="both", expand=True)

    text = module.tk.Text(
        text_frame,
        wrap="word",
        font=("Segoe UI", 10),
        borderwidth=1,
        relief="solid",
    )
    scrollbar = module.ttk.Scrollbar(text_frame, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    text.insert("1.0", message)
    text.configure(state="disabled")
    text.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    button_row = module.ttk.Frame(frame)
    button_row.pack(fill="x", pady=(12, 0))
    ok_button = module.ttk.Button(button_row, text="OK", command=dialog.destroy)
    ok_button.pack(side="right")

    dialog.bind("<Escape>", lambda _event: dialog.destroy())
    dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
    dialog.wait_visibility()
    ok_button.focus_set()
    app.wait_window(dialog)


def normalise_listening_answer(module: ModuleType, value: object) -> str:
    return module.clean_answer(value).upper()


def count_orderless_matches(user_values: list[str], correct_values: list[str]) -> int:
    user_counter = Counter(value for value in user_values if value)
    correct_counter = Counter(value for value in correct_values if value)
    return sum((user_counter & correct_counter).values())


def build_listening_report(app: object, module: ModuleType) -> str:
    score = 0
    incorrect: list[str] = []
    counted_in_group: set[int] = set()

    for group in module.ORDERLESS_GROUPS:
        qnums = list(group)
        user_values = [normalise_listening_answer(module, app.answers[q].get()) for q in qnums]
        correct_values = [normalise_listening_answer(module, module.ANSWER_KEY[q]) for q in qnums]
        group_score = count_orderless_matches(user_values, correct_values)
        score += group_score
        if group_score != len(qnums):
            q_label = f"Questions {qnums[0]}-{qnums[-1]}"
            user_text = ", ".join(app.answers[q].get().strip() or "-" for q in qnums)
            correct_group = ", ".join(correct_text(module.ANSWER_KEY[q]) for q in qnums)
            incorrect.append(
                f"{q_label}. Your answers: {user_text} | Correct answers: {correct_group} "
                f"({group_score}/{len(qnums)} correct)"
            )
        counted_in_group.update(qnums)

    for q in range(1, 41):
        if q in counted_in_group:
            continue
        user = app.answers[q].get().strip()
        if app._is_correct(q):
            score += 1
        else:
            incorrect.append(
                f"{q}. Your answer: {user or '-'} | Correct: {correct_text(module.ANSWER_KEY.get(q, '-'))}"
            )

    lines = [f"Total correct: {score}/40", f"Estimated band: {app._band(score)}", ""]
    if incorrect:
        lines.append("Incorrect answers:")
        lines.extend(incorrect)
    else:
        lines.append("Perfect score.")
    return "\n".join(lines)


def get_reading_answer(app: object, q: int) -> str:
    for part_answers in app.answers.values():
        if q in part_answers:
            return str(part_answers.get(q, "")).strip()
    return ""


def normalise_reading_answer(app: object, value: object) -> str:
    return app._normalise_answer(value).upper()


def reading_answer_matches(app: object, user_answer: str, correct_answer: object) -> bool:
    user = app._normalise_answer(user_answer)
    if isinstance(correct_answer, (list, tuple, set)):
        return any(user == app._normalise_answer(option) for option in correct_answer)
    return user == app._normalise_answer(correct_answer)


def build_reading_report(app: object, module: ModuleType) -> str:
    if hasattr(app, "_store_open_notes_if_any"):
        app._store_open_notes_if_any()

    score = 0
    incorrect: list[str] = []
    grouped_questions = {q for qnums, _answers in module.ORDERLESS_GROUPS for q in qnums}

    for qnums, correct_answers in module.ORDERLESS_GROUPS:
        user_values = [normalise_reading_answer(app, get_reading_answer(app, q)) for q in qnums]
        correct_values = [normalise_reading_answer(app, value) for value in correct_answers]
        group_score = count_orderless_matches(user_values, correct_values)
        score += group_score
        if group_score != len(qnums):
            q_label = f"Questions {qnums[0]}-{qnums[-1]}"
            user_text = ", ".join(get_reading_answer(app, q) or "-" for q in qnums)
            correct_group = ", ".join(str(value) for value in correct_answers)
            incorrect.append(
                f"{q_label}. Your answers: {user_text} | Correct answers: {correct_group} "
                f"({group_score}/{len(qnums)} correct)"
            )

    for q in sorted(module.ANSWER_KEY):
        if q in grouped_questions:
            continue
        user = get_reading_answer(app, q)
        if reading_answer_matches(app, user, module.ANSWER_KEY[q]):
            score += 1
        else:
            incorrect.append(f"{q}. Your answer: {user or '-'} | Correct: {correct_text(module.ANSWER_KEY[q])}")

    lines = [f"Total correct: {score}/40", ""]
    if incorrect:
        lines.append("Incorrect answers:")
        lines.extend(incorrect)
    else:
        lines.append("Perfect score.")
    return "\n".join(lines)


def run_listening(test: dict[str, object]) -> None:
    module = load_module(Path(test["path"]), "special_sequence_listening")

    original_on_close = module.ListeningApp._on_close

    def close_and_continue(self):
        self.quit()
        original_on_close(self)

    def submit_and_close(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        show_results_dialog(self, module, "Listening Results", build_listening_report(self, module))
        close_and_continue(self)

    def tick_and_continue(self):
        minutes, seconds = divmod(self.remaining_seconds, 60)
        self.timer_label.config(text=f"{minutes:02d}:{seconds:02d}")
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.after(1000, self._tick)
            return
        self._submit()

    module.ListeningApp._submit = submit_and_close
    module.ListeningApp._tick = tick_and_continue

    print(f"Starting {test['label']}...", flush=True)
    app = module.ListeningApp()
    app.mainloop()


def run_reading(test: dict[str, object]) -> None:
    module = load_module(Path(test["path"]), "special_sequence_reading")

    def close_and_continue(self):
        self.quit()
        self.destroy()

    def submit_and_close(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        show_results_dialog(self, module, "Reading Results", build_reading_report(self, module))
        close_and_continue(self)

    module.IELTSReadingApp._submit = submit_and_close

    print(f"Starting {test['label']}...", flush=True)
    app = module.IELTSReadingApp()
    app.mainloop()


def run_writing(test: dict[str, object]) -> None:
    module = load_module(Path(test["path"]), "special_sequence_writing")

    original_submit = module.IELTSWritingSimulator.submit_answer
    original_time_up = module.IELTSWritingSimulator.time_up

    def submit_and_stay_open(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        original_submit(self)

    def time_up_and_stay_open(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        original_time_up(self)
        if self.mode == "together":
            module.messagebox.showinfo(
                "Writing Word Count",
                f"Part 1 Word Count: {len(self.answers['task1'].split())}\n"
                f"Part 2 Word Count: {len(self.answers['task2'].split())}",
            )

    module.IELTSWritingSimulator.submit_answer = submit_and_stay_open
    module.IELTSWritingSimulator.time_up = time_up_and_stay_open

    print(f"Starting {test['label']}...", flush=True)
    app = module.IELTSWritingSimulator(
        default_book=str(test["book"]),
        default_test=str(test["test"]),
        default_mode=str(test["mode"]),
        default_task=str(test["task"]),
    )
    app.run()


def main() -> None:
    runners = {
        "listening": run_listening,
        "reading": run_reading,
        "writing": run_writing,
    }

    for test in TEST_SEQUENCE:
        runners[str(test["kind"])](test)

    print("Finished special IELTS sequence.", flush=True)


if __name__ == "__main__":
    main()
