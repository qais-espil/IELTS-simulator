from __future__ import annotations

import os
import urllib.parse
import webbrowser
from tkinter import messagebox, ttk
import tkinter as tk
from typing import Any

try:
    from .api_client import AuthApiClient, get_api_url
    from .auth_service import (
        AccessDenied,
        AuthError,
        consume_desktop_login_request as local_consume_desktop_login_request,
        create_desktop_login_request as local_create_desktop_login_request,
    )
except ImportError:  # pragma: no cover - supports running from auth_portal directly
    from api_client import AuthApiClient, get_api_url
    from auth_service import (
        AccessDenied,
        AuthError,
        consume_desktop_login_request as local_consume_desktop_login_request,
        create_desktop_login_request as local_create_desktop_login_request,
    )


AUTH_PORTAL_URL = os.environ.get("IELTS_AUTH_PORTAL_URL", "http://localhost:8501")
UPGRADE_URL = os.environ.get("IELTS_UPGRADE_URL", "").strip()
POLL_INTERVAL_MS = 1000


def _api_client() -> AuthApiClient | None:
    api_url = get_api_url()
    if not api_url:
        return None
    return AuthApiClient(api_url)


def _create_desktop_login_request() -> dict[str, Any]:
    client = _api_client()
    if client is not None:
        return client.create_desktop_login_request()
    return local_create_desktop_login_request()


def _consume_desktop_login_request(
    request_id: str,
    *,
    action: str,
    metadata: dict[str, Any] | None,
    consume_use: bool,
) -> dict[str, Any]:
    client = _api_client()
    if client is not None:
        return client.consume_desktop_login_request(
            request_id,
            action=action,
            metadata=metadata,
            consume_use=consume_use,
        )
    return local_consume_desktop_login_request(
        request_id,
        action=action,
        metadata=metadata,
        consume_use=consume_use,
    )


def _desktop_login_url(request_id: str) -> str:
    separator = "&" if "?" in AUTH_PORTAL_URL else "?"
    encoded_request = urllib.parse.quote(request_id, safe="")
    return f"{AUTH_PORTAL_URL}{separator}desktop_login={encoded_request}"


def launch_allowed(account: dict[str, Any]) -> bool:
    return bool(account.get("can_use_app")) and not bool(account.get("upgrade_required"))


def quota_label(account: dict[str, Any]) -> str:
    remaining = account.get("uses_remaining")
    if remaining is None:
        return "Unlimited access"
    return f"{remaining} free uses remaining"


class BrowserLoginDialog(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Misc,
        app_name: str,
        *,
        action: str,
        metadata: dict[str, Any] | None,
        consume_use: bool,
    ):
        super().__init__(parent)
        self.title(f"{app_name} Login")
        self.resizable(False, False)
        self.result: dict[str, Any] | None = None
        self.request_id = ""
        self.login_url = ""
        self.action = action
        self.metadata = metadata
        self.consume_use = consume_use

        backend_text = "hosted auth API" if get_api_url() else "local Streamlit auth database"
        self.status_var = tk.StringVar(value=f"Creating browser login request using {backend_text}...")
        self.url_var = tk.StringVar(value="")

        self._build(app_name)
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.bind("<Escape>", lambda _event: self._cancel())

        if parent.winfo_viewable():
            self.transient(parent)
        self.grab_set()
        self.update_idletasks()
        self._center(parent)
        self._bring_to_front()
        self._prepare_request()

    def _build(self, app_name: str) -> None:
        frame = ttk.Frame(self, padding=18)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(
            frame,
            text=f"Sign in to {app_name}",
            font=("Segoe UI", 13, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        ttk.Label(
            frame,
            text=(
                "A browser page will open. Enter your credentials in the Streamlit portal, "
                "then this window will continue automatically."
            ),
            wraplength=420,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 14))

        self.progress = ttk.Progressbar(frame, mode="indeterminate", length=420)
        self.progress.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.progress.start(12)

        ttk.Label(
            frame,
            textvariable=self.status_var,
            wraplength=420,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(0, 12))

        ttk.Entry(
            frame,
            textvariable=self.url_var,
            state="readonly",
            width=58,
        ).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(0, 14))

        self.open_button = ttk.Button(
            frame,
            text="Open login page",
            command=self._open_login_page,
            state="disabled",
        )
        self.open_button.grid(row=5, column=0, sticky="ew")

        ttk.Button(
            frame,
            text="Cancel",
            command=self._cancel,
        ).grid(row=5, column=1, sticky="ew", padx=(8, 0))

        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

    def _center(self, parent: tk.Misc) -> None:
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        parent.update_idletasks()
        if parent.winfo_viewable():
            x = parent.winfo_rootx() + max((parent.winfo_width() - width) // 2, 40)
            y = parent.winfo_rooty() + max((parent.winfo_height() - height) // 2, 40)
        else:
            x = max((self.winfo_screenwidth() - width) // 2, 40)
            y = max((self.winfo_screenheight() - height) // 2, 40)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _bring_to_front(self) -> None:
        self.deiconify()
        self.lift()
        self.attributes("-topmost", True)
        self.after(800, lambda: self.attributes("-topmost", False))
        self.after(50, self.open_button.focus_force)

    def _prepare_request(self) -> None:
        try:
            request = _create_desktop_login_request()
        except AuthError as exc:
            self.progress.stop()
            self.status_var.set(str(exc))
            return

        self.request_id = str(request.get("request_id", "")).strip()
        if not self.request_id:
            self.progress.stop()
            self.status_var.set("Auth service did not return a desktop login request.")
            return

        self.login_url = _desktop_login_url(self.request_id)
        self.url_var.set(self.login_url)
        self.open_button.configure(state="normal")
        self.status_var.set("Waiting for browser login...")
        self._open_login_page()
        self.after(POLL_INTERVAL_MS, self._poll_for_approval)

    def _open_login_page(self) -> None:
        if self.login_url:
            webbrowser.open(self.login_url)

    def _poll_for_approval(self) -> None:
        if not self.request_id:
            return

        try:
            response = _consume_desktop_login_request(
                self.request_id,
                action=self.action,
                metadata=self.metadata,
                consume_use=self.consume_use,
            )
        except AccessDenied as exc:
            self.progress.stop()
            self.status_var.set(str(exc))
            return
        except AuthError as exc:
            self.progress.stop()
            self.status_var.set(str(exc))
            return

        status = str(response.get("status", ""))
        if status == "pending":
            self.status_var.set("Waiting for browser login...")
            self.after(POLL_INTERVAL_MS, self._poll_for_approval)
            return
        if status == "expired":
            self.progress.stop()
            self.status_var.set("Login request expired. Reopen the IELTS simulator and try again.")
            return

        account = response.get("account")
        if status == "approved" and isinstance(account, dict):
            self.result = dict(account)
            self.destroy()
            return

        self.progress.stop()
        self.status_var.set("Auth service returned an unexpected desktop login response.")

    def _cancel(self) -> None:
        self.result = None
        self.destroy()


def prompt_for_session(
    parent: tk.Misc | None = None,
    app_name: str = "IELTS Simulator",
    *,
    action: str = "ielts_app_launch",
    metadata: dict[str, Any] | None = None,
    consume_use: bool = True,
) -> dict[str, Any] | None:
    owns_root = parent is None
    root = tk.Tk() if owns_root else parent
    if owns_root:
        root.withdraw()

    print(f"Opening {app_name} browser login window...", flush=True)
    dialog = BrowserLoginDialog(
        root,
        app_name,
        action=action,
        metadata=metadata,
        consume_use=consume_use,
    )
    root.wait_window(dialog)
    result = dialog.result

    if owns_root:
        root.destroy()
    return result


def _show_upgrade_prompt(reason: str) -> None:
    message = f"{reason}\n\nPlease upgrade to continue using the IELTS simulator."
    if UPGRADE_URL:
        open_upgrade = messagebox.askyesno(
            "Upgrade required",
            f"{message}\n\nOpen the upgrade page now?",
        )
        if open_upgrade:
            webbrowser.open(UPGRADE_URL)
        return

    messagebox.showwarning("Upgrade required", message)


def require_desktop_access(
    *,
    parent: tk.Misc | None = None,
    app_name: str = "IELTS Simulator",
    action: str = "ielts_app_launch",
    metadata: dict[str, Any] | None = None,
    consume_use: bool = True,
) -> dict[str, Any] | None:
    account = prompt_for_session(
        parent,
        app_name,
        action=action,
        metadata=metadata,
        consume_use=consume_use,
    )
    if account is None:
        return None

    if not account.get("launch_granted") and not launch_allowed(account):
        _show_upgrade_prompt(str(account.get("reason", "Access is blocked.")))
        return None

    if account.get("launch_granted") and account.get("uses_remaining") == 0:
        messagebox.showinfo(
            "Free limit reached",
            "This launch is allowed, but you have used all 20 free launches. "
            "The next launch will require an upgrade.",
        )

    return account
