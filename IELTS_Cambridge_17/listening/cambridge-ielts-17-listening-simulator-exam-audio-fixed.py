
import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox

TITLE = "Cambridge IELTS 17 Academic Listening Simulator"

TEST_FILES = {
    1: "cambridge-ielts-17-listening-test-1-exam-audio-fixed.py",
    2: "cambridge-ielts-17-listening-test-2-exam-audio-fixed.py",
    3: "cambridge-ielts-17-listening-test-3-exam-audio-fixed.py",
    4: "cambridge-ielts-17-listening-test-4-exam-audio-fixed.py",
}


class ListeningSimulatorLauncher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(TITLE)
        self.geometry("520x430")
        self.minsize(480, 380)
        self.configure(bg="#111827")

        tk.Label(
            self,
            text="Cambridge IELTS 17",
            bg="#111827",
            fg="white",
            font=("Segoe UI", 22, "bold"),
        ).pack(pady=(26, 4))

        tk.Label(
            self,
            text="Academic Listening Simulator",
            bg="#111827",
            fg="#d1d5db",
            font=("Segoe UI", 13),
        ).pack(pady=(0, 24))

        panel = tk.Frame(self, bg="#f9fafb", bd=1, relief="solid")
        panel.pack(fill="both", expand=True, padx=30, pady=(0, 28))

        tk.Label(
            panel,
            text="Choose a test to start",
            bg="#f9fafb",
            fg="#111827",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=(24, 14))

        for test_no in range(1, 5):
            btn = tk.Button(
                panel,
                text=f"Listening Test {test_no}",
                bg="#111827",
                fg="white",
                activebackground="#374151",
                activeforeground="white",
                relief="flat",
                font=("Segoe UI", 12, "bold"),
                command=lambda n=test_no: self.open_test(n),
            )
            btn.pack(fill="x", padx=48, pady=8, ipady=8)

        tk.Label(
            panel,
            text="Audio stays in real-exam order; clicking parts only changes the visible page.",
            bg="#f9fafb",
            fg="#6b7280",
            font=("Segoe UI", 9),
        ).pack(pady=(14, 8))

    def open_test(self, test_no):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        filename = TEST_FILES[test_no]
        path = os.path.join(base_dir, filename)

        if not os.path.exists(path):
            messagebox.showerror(
                "File not found",
                f"Could not find:\\n{filename}\\n\\nPut this launcher in the same folder as the test files.",
            )
            return

        try:
            subprocess.Popen([sys.executable, path], cwd=base_dir)
        except Exception as exc:
            messagebox.showerror("Launch error", f"Could not open {filename}\\n\\n{exc}")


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
    app = ListeningSimulatorLauncher()
    app.mainloop()
