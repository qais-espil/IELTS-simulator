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
from pathlib import Path
from types import ModuleType

from auth_portal.tkinter_client import require_desktop_access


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


def run_listening(test: dict[str, object]) -> None:
    module = load_module(Path(test["path"]), "special_sequence_listening")
    module.messagebox.showinfo = quiet_info

    original_submit = module.ListeningApp._submit

    def submit_and_close(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        original_submit(self)
        self.after(100, self._on_close)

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
    module.messagebox.showinfo = quiet_info

    original_submit = module.IELTSReadingApp._submit

    def submit_and_close(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        original_submit(self)
        self.after(100, self.destroy)

    module.IELTSReadingApp._submit = submit_and_close

    print(f"Starting {test['label']}...", flush=True)
    app = module.IELTSReadingApp()
    app.mainloop()


def run_writing(test: dict[str, object]) -> None:
    module = load_module(Path(test["path"]), "special_sequence_writing")
    module.messagebox.showinfo = quiet_info

    original_submit = module.IELTSWritingSimulator.submit_answer
    original_time_up = module.IELTSWritingSimulator.time_up

    def submit_and_close(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        original_submit(self)
        self.root.after(100, self.root.destroy)

    def time_up_and_close(self):
        if getattr(self, "_sequence_done", False):
            return
        self._sequence_done = True
        original_time_up(self)
        self.root.after(100, self.root.destroy)

    module.IELTSWritingSimulator.submit_answer = submit_and_close
    module.IELTSWritingSimulator.time_up = time_up_and_close

    print(f"Starting {test['label']}...", flush=True)
    app = module.IELTSWritingSimulator(
        default_book=str(test["book"]),
        default_test=str(test["test"]),
        default_mode=str(test["mode"]),
        default_task=str(test["task"]),
    )
    app.run()


def main() -> None:
    access = require_desktop_access(
        app_name="IELTS Simulator",
        action="special_ielts_sequence",
        metadata={
            "entrypoint": "special_ielts_sequence.py",
            "tests": [str(test["label"]) for test in TEST_SEQUENCE],
        },
    )
    if access is None:
        print("Access not granted. IELTS sequence was not started.", flush=True)
        return

    print(
        f"Access granted for {access.get('email', 'signed-in user')} "
        f"({access.get('reason', 'Full permissions granted.')})",
        flush=True,
    )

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
