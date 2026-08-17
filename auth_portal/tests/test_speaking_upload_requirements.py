from __future__ import annotations

import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


ROOT_DIR = Path(__file__).resolve().parents[2]
SPEAKING_DIR = ROOT_DIR / "speaking"
if str(SPEAKING_DIR) not in sys.path:
    sys.path.insert(0, str(SPEAKING_DIR))

from speaking_submission_window import (  # noqa: E402
    estimate_upload_seconds,
    format_upload_duration,
    format_upload_speed,
    saved_answer_audio_bytes,
)


def _stub_module(name: str, **attributes):
    module = types.ModuleType(name)
    for key, value in attributes.items():
        setattr(module, key, value)
    return module


def _load_speaking_app_for_config_test():
    """Load only the app's pure configuration helpers without audio packages."""

    stubs = {
        "numpy": _stub_module("numpy"),
        "sounddevice": _stub_module("sounddevice"),
        "soundfile": _stub_module("soundfile"),
        "speaking_audio_manifest": _stub_module(
            "speaking_audio_manifest", load_speaking_audio_manifest=Mock()
        ),
        "speaking_feedback_table": _stub_module(
            "speaking_feedback_table", save_feedback_reports=Mock()
        ),
        "speaking_modal_client": _stub_module(
            "speaking_modal_client",
            SpeakingAPIError=RuntimeError,
            SpeakingModalClient=Mock,
        ),
        "speaking_results_window": _stub_module(
            "speaking_results_window",
            play_feedback_audio=Mock(),
            show_speaking_results=Mock(),
        ),
        "speaking_word_report": _stub_module(
            "speaking_word_report", save_word_report=Mock()
        ),
        "speaking_ui_theme": _stub_module(
            "speaking_ui_theme", SpeakingTestTheme=Mock
        ),
    }
    spec = importlib.util.spec_from_file_location(
        "_speaking_app_upload_config_test", SPEAKING_DIR / "speaking_app.py"
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load speaking_app.py")
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, stubs):
        spec.loader.exec_module(module)
    return module


class SpeakingUploadRequirementTests(unittest.TestCase):
    def test_upload_estimate_uses_bits_and_decimal_megabits(self):
        seconds = estimate_upload_seconds(56_119_192, 5.0)
        self.assertAlmostEqual(seconds, 89.7907072)
        self.assertAlmostEqual(estimate_upload_seconds(56_119_192, 10.0), seconds / 2)

    def test_upload_estimate_rejects_invalid_units(self):
        with self.assertRaises(ValueError):
            estimate_upload_seconds(-1, 5.0)
        with self.assertRaises(ValueError):
            estimate_upload_seconds(100, 0)

    def test_upload_labels_use_clear_units(self):
        self.assertEqual(format_upload_duration(59.9), "Under 1 min")
        self.assertEqual(format_upload_duration(60), "About 1 min")
        self.assertEqual(format_upload_duration(121), "About 3 min")
        self.assertEqual(format_upload_speed(5.0), "5 Mbps")

    def test_saved_audio_size_counts_only_expected_answer_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            folder = Path(tmpdir)
            (folder / "answer_0.wav").write_bytes(b"a" * 100)
            (folder / "answer_1.wav").write_bytes(b"b" * 250)
            (folder / "answer_9.wav").write_bytes(b"c" * 500)
            (folder / "final_feedback.wav").write_bytes(b"d" * 1000)
            self.assertEqual(saved_answer_audio_bytes(folder, 2), 350)

    def test_sample_rate_defaults_to_16khz_and_accepts_override(self):
        app = _load_speaking_app_for_config_test()
        self.assertEqual(app.configured_sample_rate({}), 16_000)
        self.assertEqual(
            app.configured_sample_rate({"IELTS_SPEAKING_SAMPLE_RATE": "44100"}),
            44_100,
        )

    def test_sample_rate_rejects_invalid_override(self):
        app = _load_speaking_app_for_config_test()
        with self.assertRaises(ValueError):
            app.configured_sample_rate({"IELTS_SPEAKING_SAMPLE_RATE": "fast"})
        with self.assertRaises(ValueError):
            app.configured_sample_rate({"IELTS_SPEAKING_SAMPLE_RATE": "4000"})


if __name__ == "__main__":
    unittest.main()
