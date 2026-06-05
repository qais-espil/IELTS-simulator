from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from auth_portal.auth_service import (  # noqa: E402
    AccessDenied,
    AuthError,
    authenticate_user,
    authorize_user,
    complete_desktop_login_request,
    create_session,
    create_user,
    get_db_path,
    get_seat_status,
    get_user_progress,
)
from auth_portal.download_package import (  # noqa: E402
    DesktopExecutableNotFound,
    EXECUTABLE_MIME_TYPE,
    append_desktop_personalization,
    desktop_executable_filename,
    desktop_executable_path,
)


WEBSITE_URL = os.environ.get("IELTS_WEBSITE_URL", "").strip()
UPGRADE_URL = os.environ.get("IELTS_UPGRADE_URL", "").strip()
SHOW_DB_PATH = os.environ.get("IELTS_SHOW_AUTH_DB_PATH", "").strip().lower() in {"1", "true", "yes"}
DESKTOP_SESSION_TTL_HOURS = int(os.environ.get("IELTS_DESKTOP_SESSION_TTL_HOURS", str(24 * 365)))


@st.cache_data(show_spinner=False)
def desktop_app_bytes(path_text: str, modified_ns: int, size: int) -> bytes:
    _ = (modified_ns, size)
    return Path(path_text).read_bytes()


def desktop_portal_url() -> str:
    return (
        os.environ.get("IELTS_AUTH_PORTAL_URL")
        or os.environ.get("IELTS_WEBSITE_URL")
        or "http://localhost:8501"
    ).strip()


def personalized_desktop_app_bytes(
    *,
    user_id: int,
    email: str,
    path: Path,
    modified_ns: int,
    size: int,
) -> bytes:
    session = create_session(user_id, ttl_hours=DESKTOP_SESSION_TTL_HOURS)
    payload = {
        "auth_portal_url": desktop_portal_url(),
        "auth_api_url": os.environ.get("IELTS_AUTH_API_URL", "").strip(),
        "session_token": session.token,
        "expires_at": session.expires_at.isoformat(),
        "user_id": user_id,
        "email": email,
    }
    if not payload["auth_api_url"]:
        payload["auth_db_path"] = str(get_db_path())
    base_executable = desktop_app_bytes(str(path), modified_ns, size)
    return append_desktop_personalization(base_executable, payload)


def desktop_login_request_id() -> str:
    value = st.query_params.get("desktop_login", "")
    if isinstance(value, list):
        value = value[0] if value else ""
    return str(value).strip()


def set_session(user_id: int) -> None:
    st.session_state.user_id = int(user_id)


def clear_session() -> None:
    st.session_state.pop("user_id", None)
    st.session_state.pop("completed_desktop_login_request", None)


def complete_desktop_request(request_id: str, user_id: int) -> bool:
    if not request_id:
        return False
    if st.session_state.get("completed_desktop_login_request") == request_id:
        st.success("Desktop app authorized. You can return to the IELTS Tkinter app.")
        return True

    try:
        complete_desktop_login_request(request_id, user_id)
    except AccessDenied as exc:
        st.error(str(exc))
        return False
    except AuthError as exc:
        st.warning(str(exc))
        return False

    st.session_state.completed_desktop_login_request = request_id
    st.success("Desktop app authorized. You can return to the IELTS Tkinter app.")
    return True


def show_seat_status() -> dict[str, int | bool]:
    status = get_seat_status()
    col_available, col_used, col_capacity = st.columns(3)
    col_available.metric("Available seats", f"{status['available']} / {status['capacity']}")
    col_used.metric("Used seats", str(status["used"]))
    col_capacity.metric("Capacity", str(status["capacity"]))
    return status


def show_progress(user_id: int) -> None:
    st.subheader("Cambridge IELTS Academic 16 progress")
    try:
        progress = get_user_progress(user_id)
    except (AuthError, AccessDenied) as exc:
        st.warning(str(exc))
        return

    if progress["all_complete"]:
        st.success("All four Cambridge 16 tests are complete.")
    else:
        st.info(f"Current unlocked test: Test {progress['current_test']}")

    for test in progress["tests"]:
        test_number = int(test["test_number"])
        if test["is_complete"]:
            status_text = "Completed"
        elif test["is_unlocked"]:
            status_text = "Available"
        else:
            status_text = "Locked"
        completed = ", ".join(skill.title() for skill in test["completed_skills"]) or "None"
        remaining = ", ".join(skill.title() for skill in test["remaining_skills"]) or "None"
        st.write(
            f"**Test {test_number}: {status_text}.** "
            f"Completed: {completed}. Remaining: {remaining}."
        )


def show_download_section(user_id: int, email: str) -> None:
    st.subheader("Download the Windows desktop app")
    st.write(
        "Download the desktop app after signing in. The download is the Windows executable only, "
        "not the project source code."
    )
    st.caption("This download is signed in to your account. Do not share it with other users.")
    if not os.environ.get("IELTS_AUTH_API_URL", "").strip():
        st.warning(
            "For a deployed Streamlit site, configure IELTS_AUTH_API_URL so downloaded desktop apps "
            "can talk to the same hosted auth/progress database. Local development can share SQLite."
        )

    try:
        exe_path = desktop_executable_path()
    except DesktopExecutableNotFound as exc:
        st.warning("The desktop executable has not been published yet.")
        st.caption(str(exc))
        return

    stat = exe_path.stat()
    st.download_button(
        "Download IELTS Cambridge 16 Desktop (.exe)",
        data=personalized_desktop_app_bytes(
            user_id=user_id,
            email=email,
            path=exe_path,
            modified_ns=stat.st_mtime_ns,
            size=stat.st_size,
        ),
        file_name=desktop_executable_filename(exe_path),
        mime=EXECUTABLE_MIME_TYPE,
        type="primary",
    )


def show_account(user_id: int, request_id: str = "") -> None:
    try:
        account = authorize_user(user_id)
    except AccessDenied as exc:
        st.error(str(exc))
        clear_session()
        return
    except AuthError as exc:
        st.warning(str(exc))
        clear_session()
        return

    st.success(account["reason"])
    st.subheader("Account")
    st.write(f"Signed in as **{account['email']}**")

    if request_id:
        complete_desktop_request(request_id, user_id)

    show_seat_status()

    if WEBSITE_URL:
        st.link_button("Continue to website", WEBSITE_URL)

    st.divider()
    show_download_section(user_id, str(account["email"]))
    st.divider()
    show_progress(user_id)
    st.divider()

    if st.button("Log out"):
        clear_session()
        st.rerun()


def show_login(request_id: str = "") -> None:
    if request_id:
        st.info("Log in here to authorize the IELTS Tkinter desktop app.")
    else:
        st.info("Create an account or log in before downloading the Tkinter app.")

    seat_status = show_seat_status()
    seats_full = bool(seat_status["is_full"])
    if seats_full:
        st.error("All 20 seats are currently taken. New account creation is closed.")

    login_tab, signup_tab = st.tabs(("Log in", "Create account"))

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary")

        if submitted:
            try:
                user = authenticate_user(email, password)
            except AuthError as exc:
                st.error(str(exc))
            else:
                set_session(user.id)
                if request_id:
                    complete_desktop_request(request_id, user.id)
                else:
                    st.rerun()

    with signup_tab:
        with st.form("signup_form"):
            full_name = st.text_input("Full name")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input(
                "Confirm password",
                type="password",
                key="signup_confirm_password",
            )
            submitted = st.form_submit_button(
                "Create account",
                type="primary",
                disabled=seats_full,
            )

        if submitted:
            if password != confirm_password:
                st.error("Passwords do not match.")
                return
            try:
                user = create_user(email, password, full_name)
            except AuthError as exc:
                st.error(str(exc))
            else:
                set_session(user.id)
                if request_id:
                    complete_desktop_request(request_id, user.id)
                else:
                    st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="IELTS Simulator Access",
        page_icon="📘",
        layout="centered",
    )
    st.title("IELTS Simulator Access")
    st.caption("Account portal, seat status, desktop download, and desktop-login authorization.")
    if SHOW_DB_PATH:
        st.caption(f"Auth database: {get_db_path()}")

    request_id = desktop_login_request_id()
    user_id = st.session_state.get("user_id")
    if user_id:
        show_account(int(user_id), request_id)
    else:
        show_login(request_id)


if __name__ == "__main__":
    main()
