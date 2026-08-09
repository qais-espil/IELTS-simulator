from __future__ import annotations

from datetime import datetime
from html import escape
from statistics import mean
from typing import Any

import streamlit as st

from auth_portal.auth_service import AccessDenied, AuthError, authorize_user, get_user_progress


SKILL_DETAILS = {
    "listening": ("Listening", "L", "Answers and estimated band"),
    "reading": ("Reading", "R", "Answers and estimated band"),
    "writing": ("Writing", "W", "Submission status"),
    "speaking": ("Speaking", "S", "Submission status"),
}


def apply_results_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container { max-width: 1120px; padding-top: 2rem; }
        .results-kicker { color: #2563eb; font-size: .8rem; font-weight: 750;
            letter-spacing: .08em; margin-bottom: .25rem; text-transform: uppercase; }
        .results-subtitle { color: #64748b; margin: -.3rem 0 1.5rem; }
        .test-banner { align-items: center; background: linear-gradient(120deg, #eff6ff, #f8fafc);
            border: 1px solid #bfdbfe; border-radius: 14px; display: flex; gap: 1rem;
            justify-content: space-between; margin: .65rem 0 1rem; padding: 1rem 1.2rem; }
        .test-banner strong { color: #0f172a; font-size: 1rem; }
        .test-banner span { color: #64748b; font-size: .9rem; }
        .result-card { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px;
            min-height: 184px; padding: 1.1rem 1.15rem; }
        .result-card.complete { border-top: 3px solid #2563eb; }
        .result-card.pending { background: #f8fafc; }
        .skill-head { align-items: center; display: flex; gap: .65rem; }
        .skill-icon { align-items: center; background: #dbeafe; border-radius: 9px; color: #1d4ed8;
            display: inline-flex; font-size: .8rem; font-weight: 800; height: 32px;
            justify-content: center; width: 32px; }
        .skill-name { color: #0f172a; font-weight: 700; }
        .skill-caption { color: #64748b; font-size: .76rem; }
        .result-value { color: #0f172a; font-size: 1.65rem; font-weight: 760;
            letter-spacing: -.03em; margin-top: 1.15rem; }
        .result-value small { color: #64748b; font-size: .9rem; font-weight: 600; }
        .result-meta { color: #475569; font-size: .82rem; margin-top: .32rem; }
        .status-pill { background: #dcfce7; border-radius: 999px; color: #166534;
            display: inline-block; font-size: .72rem; font-weight: 700; margin-top: .8rem;
            padding: .22rem .58rem; }
        .status-pill.pending { background: #e2e8f0; color: #475569; }
        @media (max-width: 700px) { .test-banner { align-items: flex-start; flex-direction: column; } }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _format_date(value: Any) -> str:
    if not value:
        return "Date unavailable"
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return "Date unavailable"
    return parsed.strftime("%d %b %Y")


def _numeric_band(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _result_card(skill: str, completion: dict[str, Any] | None, available: bool) -> str:
    label, icon, caption = SKILL_DETAILS[skill]
    if completion:
        result = completion.get("result") if isinstance(completion.get("result"), dict) else {}
        score, total, band = result.get("score"), result.get("total"), result.get("band")
        if score is not None and total:
            value = f"{escape(str(score))}<small> / {escape(str(total))}</small>"
            detail = f"Estimated band {escape(str(band))}" if band else "Score recorded"
        elif band:
            value = f"Band {escape(str(band))}"
            detail = "Result recorded"
        else:
            value = "Submitted"
            detail = "A numeric result is not available for this skill yet"
        status, card_class, pill_class = "Completed", "complete", ""
        date_text = _format_date(completion.get("completed_at"))
        detail = f"{detail} · {date_text}"
    else:
        value = "Not completed"
        detail = "Ready in the desktop app" if available else "Finish the previous test to unlock"
        status, card_class, pill_class = ("Available", "pending", "pending") if available else ("Locked", "pending", "pending")

    return f"""
    <div class="result-card {card_class}">
      <div class="skill-head"><span class="skill-icon">{icon}</span><div>
        <div class="skill-name">{label}</div><div class="skill-caption">{caption}</div>
      </div></div>
      <div class="result-value">{value}</div>
      <div class="result-meta">{detail}</div>
      <span class="status-pill {pill_class}">{status}</span>
    </div>
    """


def render_results_page() -> None:
    apply_results_styles()
    user_id = st.session_state.get("user_id")
    if not user_id:
        st.title("Your results")
        st.info("Create your account from the Access Portal first. Your personal results will appear here after you finish a skill.")
        st.caption("Choose Access Portal from the navigation to get started.")
        return

    try:
        account = authorize_user(int(user_id))
        progress = get_user_progress(int(user_id))
    except (AuthError, AccessDenied) as exc:
        st.error(str(exc))
        return

    st.markdown('<div class="results-kicker">Performance dashboard</div>', unsafe_allow_html=True)
    st.title("Your results")
    st.markdown(
        f'<div class="results-subtitle">Cambridge IELTS Academic 16 · {escape(str(account["email"]))}</div>',
        unsafe_allow_html=True,
    )

    tests = progress["tests"]
    completed_skills = sum(len(test["completed_skills"]) for test in tests)
    completed_tests = sum(bool(test["is_complete"]) for test in tests)
    bands = [
        numeric
        for test in tests
        for completion in test.get("skill_results", {}).values()
        if (numeric := _numeric_band(completion.get("result", {}).get("band"))) is not None
    ]
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Tests completed", f"{completed_tests} / 4")
    col_b.metric("Skills completed", f"{completed_skills} / 16")
    col_c.metric("Recorded band average", f"{mean(bands):.1f}" if bands else "—")
    st.progress(completed_skills / 16, text=f"Overall progress · {completed_skills} of 16 skills")

    st.markdown("#### Test details")
    selected_number = st.radio(
        "Choose a test",
        options=[1, 2, 3, 4],
        horizontal=True,
        format_func=lambda number: f"Test {number}",
        label_visibility="collapsed",
    )
    selected = next(test for test in tests if int(test["test_number"]) == selected_number)
    completed_count = len(selected["completed_skills"])
    if selected["is_complete"]:
        state = "Complete"
        guidance = "All four skill results have been recorded."
    elif selected["is_unlocked"]:
        state = f"In progress · {completed_count}/4"
        guidance = "Finish the remaining skills in the desktop app to complete this test."
    else:
        state = "Locked"
        guidance = f"Complete Test {selected_number - 1} to unlock this test."
    st.markdown(
        f'<div class="test-banner"><strong>Test {selected_number} · {state}</strong><span>{guidance}</span></div>',
        unsafe_allow_html=True,
    )

    results = selected.get("skill_results", {})
    first_row = st.columns(2)
    second_row = st.columns(2)
    for column, skill in zip(first_row + second_row, SKILL_DETAILS):
        with column:
            st.markdown(
                _result_card(skill, results.get(skill), bool(selected["is_unlocked"])),
                unsafe_allow_html=True,
            )

    st.caption("Band figures are estimates. Writing and Speaking remain marked as submitted until a numeric assessment is recorded.")
