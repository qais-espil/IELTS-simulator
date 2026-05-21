from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR))

from ielts_writing_simulator import IELTSWritingSimulator

if __name__ == "__main__":
    IELTSWritingSimulator(default_book="Cambridge_19", default_test="test_3", default_mode="separate", default_task="task2").run()
