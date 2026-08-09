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
    authorize_user,
    allowed_email_domains,
    create_session,
    create_user,
    get_db_path,
    get_seat_status,
    get_user_progress,
    request_email_verification,
)
from auth_portal.download_package import (  # noqa: E402
    DesktopExecutableNotFound,
    DOWNLOAD_PACKAGE_MIME_TYPE,
    DOWNLOAD_PACKAGE_NAME,
    EXECUTABLE_URL_ENV_VAR,
    append_desktop_personalization,
    build_desktop_download_zip,
    desktop_executable_bytes,
    desktop_executable_filename,
    desktop_executable_path,
)
from auth_portal.results_page import render_results_page  # noqa: E402


WEBSITE_URL = os.environ.get("IELTS_WEBSITE_URL", "").strip()
UPGRADE_URL = os.environ.get("IELTS_UPGRADE_URL", "").strip()
SHOW_DB_PATH = os.environ.get("IELTS_SHOW_AUTH_DB_PATH", "").strip().lower() in {"1", "true", "yes"}
DESKTOP_SESSION_TTL_HOURS = int(os.environ.get("IELTS_DESKTOP_SESSION_TTL_HOURS", str(24 * 365)))


def apply_portal_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 3rem;
            max-width: 860px;
        }
        div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {
            border-color: #d9e2ec;
            box-shadow: 0 12px 28px rgba(15, 23, 42, 0.06);
        }
        div[data-testid="stMetric"] {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 0.8rem 0.9rem;
        }
        .portal-kicker {
            color: #475569;
            font-size: 0.95rem;
            margin-bottom: 1.25rem;
        }
        .step-label {
            color: #2563eb;
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            margin-bottom: 0.1rem;
            text-transform: uppercase;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header() -> None:
    st.title("IELTS Simulator Access Portal")
    st.markdown(
        '<p class="portal-kicker">Create your account, download the personalized desktop app, '
        "and keep track of your Cambridge IELTS Academic 16 progress.</p>",
        unsafe_allow_html=True,
    )
    if SHOW_DB_PATH:
        with st.expander("Developer details"):
            st.caption(f"Auth database: {get_db_path()}")


def render_step_label(text: str) -> None:
    st.markdown(f'<div class="step-label">{text}</div>', unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def desktop_app_bytes_from_path(path_text: str, modified_ns: int, size: int) -> bytes:
    _ = (modified_ns, size)
    return Path(path_text).read_bytes()


@st.cache_data(show_spinner=False)
def desktop_app_bytes_from_url(url: str) -> bytes:
    _ = url
    return desktop_executable_bytes()


def load_desktop_app_artifact() -> tuple[str, bytes]:
    try:
        exe_path = desktop_executable_path()
    except DesktopExecutableNotFound:
        url = os.environ.get(EXECUTABLE_URL_ENV_VAR, "").strip()
        if not url:
            raise
        return desktop_executable_filename(), desktop_app_bytes_from_url(url)

    stat = exe_path.stat()
    return (
        desktop_executable_filename(exe_path),
        desktop_app_bytes_from_path(str(exe_path), stat.st_mtime_ns, stat.st_size),
    )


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
    executable_bytes: bytes,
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
    return append_desktop_personalization(executable_bytes, payload)


def set_session(user_id: int) -> None:
    st.session_state.user_id = int(user_id)


def clear_session() -> None:
    st.session_state.pop("user_id", None)


def show_seat_status() -> dict[str, int | bool]:
    status = get_seat_status()
    with st.container(border=True):
        st.subheader("Seat availability")
        col_available, col_detail = st.columns([1, 2])
        col_available.metric("Available seats", str(status["available"]))
        col_detail.write(f"Used **{status['used']}** of **{status['capacity']}** seats.")
        if status["is_full"]:
            col_detail.warning("All seats are currently taken. New account creation is closed.")
        else:
            col_detail.success("Seats are available for new accounts.")
    return status


def show_progress(user_id: int) -> None:
    with st.container(border=True):
        st.subheader("Cambridge IELTS Academic 16 progress")
        try:
            progress = get_user_progress(user_id)
        except (AuthError, AccessDenied) as exc:
            st.warning(str(exc))
            return

        if progress["all_complete"]:
            st.success("All four Cambridge 16 tests are complete.")
        else:
            st.info(f"Currently available test: Test {progress['current_test']}")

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
            row_col, status_col = st.columns([2, 1])
            row_col.markdown(f"**Test {test_number}**")
            row_col.caption(f"Completed: {completed} | Remaining: {remaining}")
            status_col.markdown(f"**{status_text}**")


def show_download_section(user_id: int, email: str) -> None:
    with st.container(border=True):
        st.subheader("Download your Windows desktop app")
        st.write(
            "Download the personalized desktop app after creating your account. Extract the zip, "
            "then open the app from the ielts-simulator folder."
        )
        st.caption("This download is personalized for your account. Do not share it.")
        if not os.environ.get("IELTS_AUTH_API_URL", "").strip():
            with st.expander("Deployment configuration warning"):
                st.warning(
                    "For a deployed Streamlit site, configure IELTS_AUTH_API_URL so downloaded desktop apps "
                    "can talk to the same hosted auth/progress database. Local development can share SQLite."
                )

        try:
            executable_name, executable_bytes = load_desktop_app_artifact()
        except DesktopExecutableNotFound as exc:
            st.warning("The desktop executable has not been published yet.")
            st.caption(str(exc))
            return

        personalized_exe = personalized_desktop_app_bytes(
            user_id=user_id,
            email=email,
            executable_bytes=executable_bytes,
        )
        st.download_button(
            "Download IELTS Simulator (.zip)",
            data=build_desktop_download_zip(
                personalized_exe,
                executable_name=executable_name,
            ),
            file_name=DOWNLOAD_PACKAGE_NAME,
            mime=DOWNLOAD_PACKAGE_MIME_TYPE,
            type="primary",
        )


def show_account(user_id: int) -> None:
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

    with st.container(border=True):
        st.success(account["reason"])
        st.subheader("Account summary")
        st.write(f"Account created for **{account['email']}**")
        if WEBSITE_URL:
            st.link_button("Continue to website", WEBSITE_URL)

    show_seat_status()
    show_download_section(user_id, str(account["email"]))
    show_progress(user_id)


def clear_signup_verification() -> None:
    for key in (
        "pending_signup_email",
        "pending_signup_name",
        "pending_signup_expires_at",
    ):
        st.session_state.pop(key, None)


def allowed_domain_text() -> str:
    return ", ".join(f"@{domain}" for domain in allowed_email_domains())


def show_signup() -> None:
    with st.container(border=True):
        st.subheader("Create your account")
        st.write("Verify your email first, then create your account and download the desktop app.")
        st.caption(f"Allowed email domains: {allowed_domain_text()}.")

    seat_status = show_seat_status()
    seats_full = bool(seat_status["is_full"])

    pending_email = st.session_state.get("pending_signup_email")

    if not pending_email:
        with st.container(border=True):
            render_step_label("Step 1 of 2")
            st.subheader("Verify your email")
            st.caption("Use an approved email address so the portal can send your verification code.")
            with st.form("verification_request_form"):
                full_name = st.text_input(
                    "Full name",
                    key="signup_full_name",
                    placeholder="Your full name",
                )
                email = st.text_input(
                    "Email",
                    key="signup_email",
                    placeholder=f"name@{allowed_email_domains()[0]}",
                )
                requested = st.form_submit_button(
                    "Send verification code",
                    type="primary",
                    disabled=seats_full,
                )

        if requested:
            try:
                result = request_email_verification(email)
            except AuthError as exc:
                st.error(str(exc))
            else:
                st.session_state.pending_signup_email = result["email"]
                st.session_state.pending_signup_name = full_name.strip()
                st.session_state.pending_signup_expires_at = result["expires_at"]
                st.success("A verification code was sent to your email address.")
                st.rerun()
        return

    with st.container(border=True):
        render_step_label("Step 2 of 2")
        st.subheader("Enter verification code")
        st.success(f"Verification code sent to **{pending_email}**.")
        if st.session_state.get("pending_signup_expires_at"):
            st.caption(f"Code expires at {st.session_state.pending_signup_expires_at}.")
        st.caption("Check your inbox, then enter the code below. This confirms the email belongs to you.")

        with st.form("signup_form"):
            full_name = st.text_input(
                "Full name",
                value=st.session_state.get("pending_signup_name", ""),
                key="verified_signup_full_name",
                placeholder="Your full name",
            )
            verification_code = st.text_input(
                "Email verification code",
                max_chars=6,
                key="signup_verification_code",
                placeholder="6-digit code",
            )
            password = st.text_input(
                "Password",
                type="password",
                key="signup_password",
                help="Use a password you do not share with other services.",
            )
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
            user = create_user(
                str(pending_email),
                password,
                full_name,
                verification_code=verification_code,
                require_email_verification=True,
            )
        except AuthError as exc:
            st.error(str(exc))
        else:
            clear_signup_verification()
            set_session(user.id)
            st.rerun()

    resend_col, reset_col = st.columns(2)
    if resend_col.button("Resend code", disabled=seats_full):
        try:
            result = request_email_verification(str(pending_email))
        except AuthError as exc:
            st.error(str(exc))
        else:
            st.session_state.pending_signup_expires_at = result["expires_at"]
            st.success("A new verification code was sent.")
            st.rerun()

    if reset_col.button("Use another email"):
        clear_signup_verification()
        st.rerun()


def render_access_portal() -> None:
    apply_portal_styles()
    render_page_header()

    user_id = st.session_state.get("user_id")
    if user_id:
        show_account(int(user_id))
    else:
        show_signup()


def main() -> None:
    st.set_page_config(
        page_title="IELTS Simulator",
        page_icon="📘",
        layout="wide",
    )
    navigation = st.navigation(
        [
            st.Page(render_access_portal, title="Access Portal", icon="🏠", default=True),
            st.Page(render_results_page, title="Results", icon="📊"),
        ]
    )
    navigation.run()


if __name__ == "__main__":
    main()
