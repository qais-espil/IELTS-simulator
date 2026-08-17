from __future__ import annotations

import argparse

from speaking_app import run_speaking_test


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a Cambridge IELTS 16 Speaking test")
    parser.add_argument("test_number", type=int, choices=(1, 2, 3, 4), nargs="?", default=1)
    args = parser.parse_args()
    run_speaking_test(args.test_number)
