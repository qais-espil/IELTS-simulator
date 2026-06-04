from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from auth_portal.auth_service import (
    AccessDenied,
    AuthError,
    authenticate_user,
    authorize_user,
    complete_desktop_login_request,
    create_user,
    get_db_path,
    record_user_use,
)


WEBSITE_URL = os.environ.get("IELTS_WEBSITE_URL", "").strip()
UPGRADE_URL = os.environ.get("IELTS_UPGRADE_URL", "").strip()
SHOW_DB_PATH = os.environ.get("IELTS_SHOW_AUTH_DB_PATH", "").strip().lower() in {"1", "true", "yes"}
ENABLE_USAGE_TEST = os.environ.get("IELTS_ENABLE_PORTAL_USAGE_TEST", "").strip().lower() in {"1", "true", "yes"}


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
        st.success("Desktop app authorized. You can return to the IELTS simulator.")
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
    st.success("Desktop app authorized. You can return to the IELTS simulator.")
    return True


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

    col_plan, col_uses, col_remaining = st.columns(3)
    col_plan.metric("Plan", str(account["plan"]).title())
    col_uses.metric("Uses", str(account["uses_consumed"]))
    col_remaining.metric(
        "Remaining",
        "Unlimited" if account["uses_remaining"] is None else str(account["uses_remaining"]),
    )

    if WEBSITE_URL:
        st.link_button("Continue to website", WEBSITE_URL)

    st.divider()

    if account["upgrade_required"]:
        st.error("You have used all 20 free launches. Upgrade is required to continue.")
        if UPGRADE_URL:
            st.link_button("Upgrade", UPGRADE_URL)
        else:
            st.button("Upgrade", disabled=True)
    elif ENABLE_USAGE_TEST:
        st.caption("Development-only quota test")
        if st.button("Record one app use"):
            try:
                updated_permissions = record_user_use(
                    user_id,
                    metadata={"source": "streamlit_portal_usage_test"},
                )
            except AccessDenied as exc:
                st.error(str(exc))
            except AuthError as exc:
                st.warning(str(exc))
            else:
                remaining = updated_permissions["uses_remaining"]
                if remaining is None:
                    st.success("Use recorded. Account has unlimited access.")
                elif remaining > 0:
                    st.success(f"Use recorded. {remaining} free uses remaining.")
                else:
                    st.warning("Use recorded. Free limit reached; upgrade is now required.")
                st.rerun()

    if st.button("Log out"):
        clear_session()
        st.rerun()


def show_login(request_id: str = "") -> None:
    if request_id:
        st.info("Log in here to authorize the IELTS desktop app.")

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
            submitted = st.form_submit_button("Create account", type="primary")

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
        page_icon="IELTS",
        layout="centered",
    )
    st.title("IELTS Simulator Access")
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
