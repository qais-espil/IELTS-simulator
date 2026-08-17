from __future__ import annotations

import ast
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


ROOT_DIR = Path(__file__).resolve().parents[2]
SIMULATOR_PATH = (
    ROOT_DIR
    / "IELTS_Cambridge_16"
    / "writing"
    / "IELTS_Cambridge_16"
    / "writing"
    / "ielts_writing_simulator.py"
)


def _load_simulator_module():
    spec = importlib.util.spec_from_file_location(
        "_writing_early_submission_test",
        SIMULATOR_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the active Writing simulator.")
    module = importlib.util.module_from_spec(spec)
    requests_stub = types.ModuleType("requests")
    pil_stub = types.ModuleType("PIL")
    image_stub = types.ModuleType("PIL.Image")
    image_tk_stub = types.ModuleType("PIL.ImageTk")
    pil_stub.Image = image_stub
    pil_stub.ImageTk = image_tk_stub
    with patch.dict(
        sys.modules,
        {
            "requests": requests_stub,
            "PIL": pil_stub,
            "PIL.Image": image_stub,
            "PIL.ImageTk": image_tk_stub,
        },
    ):
        spec.loader.exec_module(module)
    return module


class WritingEarlySubmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = _load_simulator_module()

    def _simulator(self, task1: str, task2: str):
        return SimpleNamespace(
            timer_running=True,
            remaining_seconds=20 * 60,
            mode="together",
            active_task="task1",
            answers={"task1": task1, "task2": task2},
            save_current_text=Mock(),
            answer_box=SimpleNamespace(config=Mock()),
            submit_button=SimpleNamespace(config=Mock()),
            format_time=lambda seconds: f"{seconds // 60:02d}:{seconds % 60:02d}",
            set_api_status=Mock(),
            show_task2_feedback_window=Mock(),
            submit_task1_to_modal_after_submit=Mock(),
            submit_task2_to_modal_after_submit=Mock(),
        )

    def test_submit_button_starts_enabled_during_countdown(self):
        tree = ast.parse(SIMULATOR_PATH.read_text(encoding="utf-8"))
        submit_button_calls = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign) or len(node.targets) != 1:
                continue
            target = node.targets[0]
            if not (
                isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id == "self"
                and target.attr == "submit_button"
                and isinstance(node.value, ast.Call)
            ):
                continue
            submit_button_calls.append(node.value)

        self.assertEqual(len(submit_button_calls), 1)
        state_keyword = next(
            keyword
            for keyword in submit_button_calls[0].keywords
            if keyword.arg == "state"
        )
        self.assertIsInstance(state_keyword.value, ast.Constant)
        self.assertEqual(state_keyword.value.value, "normal")

    def test_valid_answers_can_submit_while_time_remains(self):
        simulator = self._simulator("Task 1 answer", "Task 2 answer")

        with patch.object(self.module.messagebox, "showwarning") as warning:
            with patch.object(self.module.messagebox, "showinfo") as info:
                accepted = self.module.IELTSWritingSimulator.submit_answer(simulator)

        self.assertTrue(accepted)
        self.assertFalse(simulator.timer_running)
        self.assertTrue(simulator.finished)
        simulator.submit_task1_to_modal_after_submit.assert_called_once_with()
        simulator.submit_task2_to_modal_after_submit.assert_called_once_with()
        warning.assert_not_called()
        self.assertIn("Time left: 20:00", info.call_args.args[1])

    def test_empty_answers_are_still_rejected_before_time_ends(self):
        simulator = self._simulator("", "")

        with patch.object(self.module.messagebox, "showwarning") as warning:
            with patch.object(self.module.messagebox, "showinfo"):
                accepted = self.module.IELTSWritingSimulator.submit_answer(simulator)

        self.assertFalse(accepted)
        self.assertTrue(simulator.timer_running)
        simulator.submit_task1_to_modal_after_submit.assert_not_called()
        simulator.submit_task2_to_modal_after_submit.assert_not_called()
        warning.assert_called_once_with(
            "Empty answers",
            "Please type at least one writing answer before submitting.",
        )


if __name__ == "__main__":
    unittest.main()
