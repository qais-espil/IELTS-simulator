from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import smtplib
import sqlite3
from email.message import EmailMessage
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


FREE_USE_LIMIT = 20  # Legacy launch counter value; seat capacity is enforced by SEAT_LIMIT.
SEAT_LIMIT = 20
ALLOWED_EMAIL_DOMAINS = ("gmail.com", "hotmail.com", "outlook.com")
GMAIL_LOCAL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9.]*[a-z0-9])?$")
MICROSOFT_LOCAL_RE = re.compile(r"^[a-z0-9_-](?:[a-z0-9._-]*[a-z0-9_-])?$")
EMAIL_VERIFICATION_CODE_DIGITS = 6
EMAIL_VERIFICATION_ATTEMPT_LIMIT = 5
CAMBRIDGE_BOOK_NUMBER = 16
TEST_NUMBERS = (1, 2, 3, 4)
SKILLS = ("speaking", "listening", "reading", "writing")
SESSION_TTL_HOURS = 24
DESKTOP_LOGIN_REQUEST_TTL_MINUTES = 10
PASSWORD_ITERATIONS = 260_000
DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "auth.sqlite"
PAID_PLANS = {"paid", "pro", "premium", "admin"}
PERMISSION_SCOPES = (
    "ielts:launch",
    "ielts:listening",
    "ielts:reading",
    "ielts:writing",
    "ielts:speaking",
)


class AuthError(Exception):
    """Raised when authentication or authorization fails."""


class AccessDenied(AuthError):
    """Raised when a valid user is blocked by seat, status, or progress rules."""


@dataclass(frozen=True)
class User:
    id: int
    email: str
    full_name: str
    role: str
    plan: str
    use_count: int
    use_limit: int
    is_active: bool


@dataclass(frozen=True)
class Session:
    token: str
    user: User
    expires_at: datetime


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _to_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


def _from_iso(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _is_paid_plan(plan: str) -> bool:
    return plan.strip().lower() in PAID_PLANS


def _clean_env_value(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def _load_project_dotenv() -> None:
    """Load local .env values without requiring python-dotenv.

    Environment variables that are already set by the shell/hosting provider win
    over values in .env. This keeps production config explicit while making local
    Windows/Streamlit testing easy.
    """
    dotenv_path = Path(__file__).resolve().parents[1] / ".env"
    if not dotenv_path.exists():
        return

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if not key or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            continue
        os.environ.setdefault(key, _clean_env_value(value))


_load_project_dotenv()


def get_db_path() -> Path:
    configured = os.environ.get("IELTS_AUTH_DB_PATH")
    if configured:
        return Path(configured).expanduser().resolve()
    return DEFAULT_DB_PATH


def normalize_email(email: str) -> str:
    normalized = email.strip().lower()
    if not re.fullmatch(r"[a-z0-9._-]+@[a-z0-9.-]+", normalized):
        raise AuthError("Enter a valid email address.")
    return normalized


def allowed_email_domains() -> tuple[str, ...]:
    return ALLOWED_EMAIL_DOMAINS


def validate_allowed_signup_email(email: str) -> str:
    normalized = normalize_email(email)
    local_part, domain = normalized.rsplit("@", 1)
    if domain not in ALLOWED_EMAIL_DOMAINS:
        allowed = ", ".join(f"@{domain}" for domain in ALLOWED_EMAIL_DOMAINS)
        raise AuthError(f"Use an email address ending in one of: {allowed}.")
    if ".." in local_part:
        raise AuthError("Email usernames cannot contain consecutive periods.")
    if domain == "gmail.com":
        if local_part in {"abuse", "postmaster"}:
            raise AuthError("Use a personal Gmail address.")
        if not 6 <= len(local_part) <= 30 or not GMAIL_LOCAL_RE.fullmatch(local_part):
            raise AuthError(
                "Gmail addresses must use 6-30 letters, numbers, or periods, "
                "and cannot start or end with a period."
            )
    elif len(local_part) > 64 or not MICROSOFT_LOCAL_RE.fullmatch(local_part):
        raise AuthError(
            "Hotmail and Outlook addresses may use letters, numbers, periods, "
            "underscores, or hyphens, and cannot start or end with a period."
        )
    return normalized


def hash_password(password: str) -> str:
    if len(password) < 8:
        raise AuthError("Password must be at least 8 characters.")

    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )
    return "$".join(
        (
            "pbkdf2_sha256",
            str(PASSWORD_ITERATIONS),
            base64.b64encode(salt).decode("ascii"),
            base64.b64encode(digest).decode("ascii"),
        )
    )


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, salt, expected = stored_hash.split("$", 3)
    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        base64.b64decode(salt.encode("ascii")),
        int(iterations),
    )
    return hmac.compare_digest(
        base64.b64encode(digest).decode("ascii"),
        expected,
    )


def _clean_token(token: str) -> str:
    cleaned = token.strip()
    if not cleaned:
        raise AuthError("Missing session token.")
    return cleaned


def _clean_desktop_login_request_id(request_id: str) -> str:
    cleaned = request_id.strip()
    if len(cleaned) < 16 or any(char.isspace() for char in cleaned):
        raise AuthError("Invalid desktop login request.")
    return cleaned


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    try:
        conn.execute("PRAGMA journal_mode = WAL")
    except sqlite3.DatabaseError:
        # Some special SQLite targets do not support WAL. The auth logic still works.
        pass
    return conn


@contextmanager
def db_connection(db_path: Path | None = None):
    conn = connect(db_path)
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()
    finally:
        conn.close()


def init_database(db_path: Path | None = None) -> None:
    with db_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL DEFAULT 'student',
                plan TEXT NOT NULL DEFAULT 'free',
                use_count INTEGER NOT NULL DEFAULT 0,
                use_limit INTEGER NOT NULL DEFAULT 20,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                revoked_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS usage_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT,
                action TEXT NOT NULL,
                metadata TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (session_token) REFERENCES sessions(token)
            );

            CREATE TABLE IF NOT EXISTS desktop_login_requests (
                request_id TEXT PRIMARY KEY,
                user_id INTEGER,
                status TEXT NOT NULL DEFAULT 'pending',
                expires_at TEXT NOT NULL,
                completed_at TEXT,
                consumed_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS email_verifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                purpose TEXT NOT NULL DEFAULT 'signup',
                code_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                expires_at TEXT NOT NULL,
                verified_at TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS skill_completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_number INTEGER NOT NULL,
                test_number INTEGER NOT NULL,
                skill TEXT NOT NULL,
                metadata TEXT NOT NULL DEFAULT '{}',
                completed_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                UNIQUE (user_id, book_number, test_number, skill)
            );

            CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
            CREATE INDEX IF NOT EXISTS idx_usage_events_user_id ON usage_events(user_id);
            CREATE INDEX IF NOT EXISTS idx_desktop_login_requests_user_id
                ON desktop_login_requests(user_id);
            CREATE INDEX IF NOT EXISTS idx_desktop_login_requests_expires_at
                ON desktop_login_requests(expires_at);
            CREATE INDEX IF NOT EXISTS idx_email_verifications_email_purpose
                ON email_verifications(email, purpose, created_at);
            CREATE INDEX IF NOT EXISTS idx_email_verifications_expires_at
                ON email_verifications(expires_at);
            CREATE INDEX IF NOT EXISTS idx_skill_completions_user_book_test
                ON skill_completions(user_id, book_number, test_number);
            """
        )


def _row_to_user(row: sqlite3.Row) -> User:
    return User(
        id=int(row["id"]),
        email=str(row["email"]),
        full_name=str(row["full_name"]),
        role=str(row["role"]),
        plan=str(row["plan"]),
        use_count=int(row["use_count"]),
        use_limit=int(row["use_limit"]),
        is_active=bool(row["is_active"]),
    )


def _session_from_row(row: sqlite3.Row, token: str) -> Session:
    expires_at = _from_iso(str(row["expires_at"]))
    if expires_at <= _utc_now():
        raise AuthError("Session has expired. Please log in again.")

    user = _row_to_user(row)
    if not user.is_active:
        raise AccessDenied("This account is inactive.")
    return Session(token=token, user=user, expires_at=expires_at)


def _fetch_session_row(conn: sqlite3.Connection, token: str) -> sqlite3.Row | None:
    return conn.execute(
        """
        SELECT
            sessions.token,
            sessions.expires_at,
            users.*
        FROM sessions
        JOIN users ON users.id = sessions.user_id
        WHERE sessions.token = ?
          AND sessions.revoked_at IS NULL
        """,
        (token,),
    ).fetchone()



def _verification_ttl_minutes() -> int:
    raw = os.environ.get("IELTS_EMAIL_VERIFICATION_TTL_MINUTES", "15").strip()
    try:
        return max(1, int(raw))
    except ValueError:
        return 15


def _verification_code_hash(email: str, code: str, salt: str) -> str:
    payload = f"{email}:{code}:{salt}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _generate_verification_code() -> str:
    max_value = 10 ** EMAIL_VERIFICATION_CODE_DIGITS
    return f"{secrets.randbelow(max_value):0{EMAIL_VERIFICATION_CODE_DIGITS}d}"


def _smtp_bool(name: str, default: bool = True) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _smtp_port() -> int:
    raw = os.environ.get("IELTS_SMTP_PORT", "587").strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise AuthError("IELTS_SMTP_PORT must be a number.") from exc


def _smtp_sender() -> str:
    return (
        os.environ.get("IELTS_SMTP_FROM_EMAIL")
        or os.environ.get("IELTS_SMTP_USERNAME")
        or ""
    ).strip()


def send_verification_email(email: str, code: str, expires_at: datetime) -> None:
    """Send the one-time signup verification code using SMTP settings."""
    host = os.environ.get("IELTS_SMTP_HOST", "").strip()
    sender = _smtp_sender()
    if not host or not sender:
        raise AuthError(
            "Email verification is not configured. Set IELTS_SMTP_HOST and "
            "IELTS_SMTP_FROM_EMAIL before allowing account creation."
        )

    username = os.environ.get("IELTS_SMTP_USERNAME", "").strip()
    password = os.environ.get("IELTS_SMTP_PASSWORD", "").strip()
    from_name = os.environ.get("IELTS_SMTP_FROM_NAME", "IELTS Simulator").strip()

    message = EmailMessage()
    message["Subject"] = "Your IELTS Simulator verification code"
    message["From"] = f"{from_name} <{sender}>" if from_name else sender
    message["To"] = email
    message.set_content(
        "Your IELTS Simulator verification code is "
        f"{code}.\n\nThis code expires at {expires_at.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}.\n"
        "If you did not request this, ignore this email."
    )

    use_ssl = _smtp_bool("IELTS_SMTP_USE_SSL", False)
    smtp_class = smtplib.SMTP_SSL if use_ssl else smtplib.SMTP

    try:
        with smtp_class(host, _smtp_port(), timeout=20) as smtp:
            smtp.ehlo()
            if not use_ssl and _smtp_bool("IELTS_SMTP_STARTTLS", True):
                smtp.starttls()
                smtp.ehlo()
            if username or password:
                smtp.login(username, password)
            smtp.send_message(message)
    except OSError as exc:
        raise AuthError(f"Could not send verification email: {exc}") from exc
    except smtplib.SMTPException as exc:
        raise AuthError(f"Could not send verification email: {exc}") from exc


def request_email_verification(
    email: str,
    db_path: Path | None = None,
    *,
    purpose: str = "signup",
) -> dict[str, Any]:
    init_database(db_path)
    if purpose != "signup":
        raise AuthError("Unsupported verification purpose.")
    normalized = validate_allowed_signup_email(email)
    if get_user_by_email(normalized, db_path) is not None:
        raise AuthError("An account with this email already exists.")

    now = _utc_now()
    expires_at = now + timedelta(minutes=_verification_ttl_minutes())
    code = _generate_verification_code()
    salt = secrets.token_hex(16)
    code_hash = _verification_code_hash(normalized, code, salt)

    with db_connection(db_path) as conn:
        conn.execute(
            """
            DELETE FROM email_verifications
            WHERE expires_at <= ?
               OR attempts >= ?
            """,
            (_to_iso(now), EMAIL_VERIFICATION_ATTEMPT_LIMIT),
        )
        conn.execute(
            """
            INSERT INTO email_verifications (
                email,
                purpose,
                code_hash,
                salt,
                expires_at,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (normalized, purpose, code_hash, salt, _to_iso(expires_at), _to_iso(now)),
        )

    send_verification_email(normalized, code, expires_at)
    return {
        "email": normalized,
        "purpose": purpose,
        "expires_at": _to_iso(expires_at),
        "ttl_minutes": _verification_ttl_minutes(),
        "status": "sent",
    }


def verify_email_code(
    email: str,
    code: str,
    db_path: Path | None = None,
    *,
    purpose: str = "signup",
) -> dict[str, Any]:
    init_database(db_path)
    normalized = validate_allowed_signup_email(email)
    cleaned_code = code.strip().replace(" ", "")
    if not re.fullmatch(r"\d{" + str(EMAIL_VERIFICATION_CODE_DIGITS) + r"}", cleaned_code):
        raise AuthError("Enter the 6-digit verification code sent to your email.")

    now = _utc_now()
    now_iso = _to_iso(now)
    with db_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT *
            FROM email_verifications
            WHERE email = ?
              AND purpose = ?
              AND verified_at IS NULL
            ORDER BY created_at DESC, id DESC
            LIMIT 1
            """,
            (normalized, purpose),
        ).fetchone()

        if row is None:
            raise AuthError("Request a verification code before creating the account.")
        if _from_iso(str(row["expires_at"])) <= now:
            raise AuthError("Verification code expired. Request a new code.")
        if int(row["attempts"]) >= EMAIL_VERIFICATION_ATTEMPT_LIMIT:
            raise AuthError("Too many incorrect verification attempts. Request a new code.")

        expected = _verification_code_hash(normalized, cleaned_code, str(row["salt"]))
        if not hmac.compare_digest(expected, str(row["code_hash"])):
            conn.execute(
                "UPDATE email_verifications SET attempts = attempts + 1 WHERE id = ?",
                (int(row["id"]),),
            )
            raise AuthError("Incorrect verification code.")

        conn.execute(
            "UPDATE email_verifications SET verified_at = ? WHERE id = ?",
            (now_iso, int(row["id"])),
        )

    return {"email": normalized, "purpose": purpose, "verified": True}

def get_user_by_email(email: str, db_path: Path | None = None) -> User | None:
    init_database(db_path)
    normalized = normalize_email(email)
    with db_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (normalized,),
        ).fetchone()
    return _row_to_user(row) if row else None


def get_user_by_id(user_id: int, db_path: Path | None = None) -> User | None:
    init_database(db_path)
    with db_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return _row_to_user(row) if row else None


def get_seat_status(db_path: Path | None = None) -> dict[str, Any]:
    """Return the account-seat status for the Streamlit signup page.

    A seat is one registered account. The app capacity is intentionally capped at
    20 accounts until the limit is changed here or moved to a plan/admin system.
    """
    init_database(db_path)
    with db_connection(db_path) as conn:
        used = int(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])
    available = max(SEAT_LIMIT - used, 0)
    return {
        "capacity": SEAT_LIMIT,
        "used": used,
        "available": available,
        "is_full": available <= 0,
    }


def create_user(
    email: str,
    password: str,
    full_name: str = "",
    db_path: Path | None = None,
    *,
    verification_code: str | None = None,
    require_email_verification: bool = True,
) -> User:
    init_database(db_path)
    normalized = validate_allowed_signup_email(email)
    if require_email_verification:
        if verification_code is None:
            raise AuthError("Enter the verification code sent to your email.")
        verify_email_code(normalized, verification_code, db_path)
    password_hash = hash_password(password)
    now = _to_iso(_utc_now())

    try:
        with db_connection(db_path) as conn:
            # Acquire the write lock before counting seats so two signups cannot
            # both see the final available seat at the same time.
            conn.execute("BEGIN IMMEDIATE")
            seats_used = int(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])
            if seats_used >= SEAT_LIMIT:
                raise AccessDenied("No seats are available. Account capacity is full.")

            cursor = conn.execute(
                """
                INSERT INTO users (
                    email,
                    password_hash,
                    full_name,
                    use_limit,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    normalized,
                    password_hash,
                    full_name.strip(),
                    FREE_USE_LIMIT,
                    now,
                    now,
                ),
            )
            user_id = int(cursor.lastrowid)
    except sqlite3.IntegrityError as exc:
        raise AuthError("An account with this email already exists.") from exc

    user = get_user_by_id(user_id, db_path)
    if user is None:
        raise AuthError("Could not create account.")
    return user

def authenticate_user(
    email: str,
    password: str,
    db_path: Path | None = None,
) -> User:
    init_database(db_path)
    normalized = normalize_email(email)

    with db_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (normalized,),
        ).fetchone()

    if row is None or not verify_password(password, str(row["password_hash"])):
        raise AuthError("Invalid email or password.")

    user = _row_to_user(row)
    if not user.is_active:
        raise AccessDenied("This account is inactive.")
    return user


def _create_session_for_user_in_conn(
    conn: sqlite3.Connection,
    user: User,
    *,
    ttl_hours: int = SESSION_TTL_HOURS,
    now: datetime | None = None,
) -> Session:
    token = secrets.token_urlsafe(32)
    created_at = now or _utc_now()
    expires_at = created_at + timedelta(hours=ttl_hours)
    conn.execute(
        """
        INSERT INTO sessions (token, user_id, expires_at, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (token, user.id, _to_iso(expires_at), _to_iso(created_at)),
    )
    return Session(token=token, user=user, expires_at=expires_at)


def create_session(
    user_id: int,
    db_path: Path | None = None,
    ttl_hours: int = SESSION_TTL_HOURS,
) -> Session:
    init_database(db_path)
    user = get_user_by_id(user_id, db_path)
    if user is None:
        raise AuthError("User was not found.")
    if not user.is_active:
        raise AccessDenied("This account is inactive.")

    with db_connection(db_path) as conn:
        return _create_session_for_user_in_conn(conn, user, ttl_hours=ttl_hours)

def login(
    email: str,
    password: str,
    db_path: Path | None = None,
) -> Session:
    user = authenticate_user(email, password, db_path)
    return create_session(user.id, db_path)


def validate_session(token: str, db_path: Path | None = None) -> Session:
    init_database(db_path)
    cleaned = _clean_token(token)

    with db_connection(db_path) as conn:
        row = _fetch_session_row(conn, cleaned)

    if row is None:
        raise AuthError("Session was not found.")
    return _session_from_row(row, cleaned)


def revoke_session(token: str, db_path: Path | None = None) -> None:
    init_database(db_path)
    cleaned = token.strip()
    if not cleaned:
        return
    with db_connection(db_path) as conn:
        conn.execute(
            "UPDATE sessions SET revoked_at = ? WHERE token = ?",
            (_to_iso(_utc_now()), cleaned),
        )


def set_user_plan(email: str, plan: str, db_path: Path | None = None) -> User:
    """Small admin helper for manual upgrades while payment integration is pending."""
    init_database(db_path)
    normalized = normalize_email(email)
    cleaned_plan = plan.strip().lower()
    if cleaned_plan not in {"free", *PAID_PLANS}:
        raise AuthError("Plan must be one of: free, paid, pro, premium, admin.")

    with db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            UPDATE users
            SET plan = ?, updated_at = ?
            WHERE email = ?
            """,
            (cleaned_plan, _to_iso(_utc_now()), normalized),
        )
        if cursor.rowcount != 1:
            raise AuthError("User was not found.")

    user = get_user_by_email(normalized, db_path)
    if user is None:
        raise AuthError("User was not found.")
    return user


def get_permissions(user: User) -> dict[str, Any]:
    """Return access permissions.

    Access is now seat-based: once an account exists and is active, the user can
    open the desktop app. The old free-use quota fields are kept in the payload
    for backward compatibility, but they no longer block launches.
    """
    can_use_app = bool(user.is_active)

    if not user.is_active:
        reason = "Account is inactive."
    else:
        reason = "Seat active. Full permissions granted."

    return {
        "can_use_app": can_use_app,
        "full_permissions": can_use_app,
        "permission_scopes": list(PERMISSION_SCOPES) if can_use_app else [],
        "plan": user.plan,
        "uses_consumed": user.use_count,
        "use_limit": None,
        "uses_remaining": None,
        "upgrade_required": False,
        "reason": reason,
        "seat_limit": SEAT_LIMIT,
    }

def account_payload_for_user(user: User) -> dict[str, Any]:
    permissions = get_permissions(user)
    return {
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        **permissions,
    }


def account_payload(session: Session) -> dict[str, Any]:
    return {
        "token": session.token,
        "expires_at": _to_iso(session.expires_at),
        **account_payload_for_user(session.user),
    }


def authorize_session(token: str, db_path: Path | None = None) -> dict[str, Any]:
    session = validate_session(token, db_path)
    return account_payload(session)


def authorize_user(user_id: int, db_path: Path | None = None) -> dict[str, Any]:
    user = get_user_by_id(user_id, db_path)
    if user is None:
        raise AuthError("User was not found.")
    if not user.is_active:
        raise AccessDenied("This account is inactive.")
    return account_payload_for_user(user)


def _record_use_for_user(
    conn: sqlite3.Connection,
    user: User,
    action: str,
    metadata_json: str,
    now_iso: str,
    session_token: str | None = None,
) -> dict[str, Any]:
    """Record a launch/use event without consuming a limited quota.

    The application capacity is enforced at signup by seats. This counter is now
    analytics/audit data only and does not block an active account.
    """
    cursor = conn.execute(
        """
        UPDATE users
        SET use_count = use_count + 1,
            updated_at = ?
        WHERE id = ?
          AND is_active = 1
        """,
        (now_iso, user.id),
    )
    if cursor.rowcount != 1:
        raise AccessDenied("This account is inactive.")

    conn.execute(
        """
        INSERT INTO usage_events (user_id, session_token, action, metadata, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user.id, session_token, action, metadata_json, now_iso),
    )

    refreshed_row = conn.execute(
        "SELECT * FROM users WHERE id = ?",
        (user.id,),
    ).fetchone()
    if refreshed_row is None:
        raise AuthError("Could not refresh account after recording use.")
    refreshed_user = _row_to_user(refreshed_row)
    return get_permissions(refreshed_user)

def record_use(
    token: str,
    action: str = "ielts_app_launch",
    metadata: dict[str, Any] | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Record one app-use event for analytics/auditing.

    Account capacity is enforced by seats during signup, not by launch count.
    """
    init_database(db_path)
    cleaned = _clean_token(token)
    now = _to_iso(_utc_now())
    metadata_json = json.dumps(metadata or {}, sort_keys=True)

    with db_connection(db_path) as conn:
        row = _fetch_session_row(conn, cleaned)
        if row is None:
            raise AuthError("Session was not found.")

        session = _session_from_row(row, cleaned)
        return _record_use_for_user(conn, session.user, action, metadata_json, now, session.token)


def record_user_use(
    user_id: int,
    action: str = "ielts_app_launch",
    metadata: dict[str, Any] | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    init_database(db_path)
    user = get_user_by_id(user_id, db_path)
    if user is None:
        raise AuthError("User was not found.")
    if not user.is_active:
        raise AccessDenied("This account is inactive.")

    now = _to_iso(_utc_now())
    metadata_json = json.dumps(metadata or {}, sort_keys=True)
    with db_connection(db_path) as conn:
        return _record_use_for_user(conn, user, action, metadata_json, now)


def create_desktop_login_request(
    db_path: Path | None = None,
    ttl_minutes: int = DESKTOP_LOGIN_REQUEST_TTL_MINUTES,
) -> dict[str, Any]:
    init_database(db_path)
    now = _utc_now()
    expires_at = now + timedelta(minutes=ttl_minutes)

    for _ in range(5):
        request_id = secrets.token_urlsafe(24)
        try:
            with db_connection(db_path) as conn:
                conn.execute(
                    """
                    DELETE FROM desktop_login_requests
                    WHERE expires_at <= ?
                       OR status IN ('expired', 'consumed')
                    """,
                    (_to_iso(now),),
                )
                conn.execute(
                    """
                    INSERT INTO desktop_login_requests (
                        request_id,
                        status,
                        expires_at,
                        created_at
                    )
                    VALUES (?, 'pending', ?, ?)
                    """,
                    (request_id, _to_iso(expires_at), _to_iso(now)),
                )
            return {
                "request_id": request_id,
                "expires_at": _to_iso(expires_at),
                "ttl_minutes": ttl_minutes,
            }
        except sqlite3.IntegrityError:
            continue

    raise AuthError("Could not create a desktop login request. Please try again.")


def complete_desktop_login_request(
    request_id: str,
    user_id: int,
    db_path: Path | None = None,
) -> dict[str, Any]:
    init_database(db_path)
    cleaned = _clean_desktop_login_request_id(request_id)
    user = get_user_by_id(user_id, db_path)
    if user is None:
        raise AuthError("User was not found.")
    if not user.is_active:
        raise AccessDenied("This account is inactive.")

    now = _utc_now()
    now_iso = _to_iso(now)
    with db_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT request_id, user_id, status, expires_at, consumed_at
            FROM desktop_login_requests
            WHERE request_id = ?
            """,
            (cleaned,),
        ).fetchone()

        if row is None:
            raise AuthError("Desktop login request was not found. Reopen the desktop app.")
        if row["consumed_at"] is not None or row["status"] == "consumed":
            raise AuthError("Desktop login request has already been used.")
        if _from_iso(str(row["expires_at"])) <= now:
            conn.execute(
                "UPDATE desktop_login_requests SET status = 'expired' WHERE request_id = ?",
                (cleaned,),
            )
            raise AuthError("Desktop login request has expired. Reopen the desktop app.")
        if row["status"] == "approved":
            if row["user_id"] == user.id:
                return account_payload_for_user(user)
            raise AuthError("Desktop login request was already approved by another account.")
        if row["status"] != "pending":
            raise AuthError("Desktop login request is no longer pending.")

        cursor = conn.execute(
            """
            UPDATE desktop_login_requests
            SET user_id = ?,
                status = 'approved',
                completed_at = ?
            WHERE request_id = ?
              AND status = 'pending'
            """,
            (user.id, now_iso, cleaned),
        )
        if cursor.rowcount != 1:
            raise AuthError("Desktop login request could not be approved.")

    return account_payload_for_user(user)


def consume_desktop_login_request(
    request_id: str,
    action: str = "ielts_app_launch",
    metadata: dict[str, Any] | None = None,
    consume_use: bool = True,
    db_path: Path | None = None,
) -> dict[str, Any]:
    init_database(db_path)
    cleaned = _clean_desktop_login_request_id(request_id)
    now = _utc_now()
    now_iso = _to_iso(now)
    metadata_json = json.dumps(metadata or {}, sort_keys=True)

    with db_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT
                desktop_login_requests.request_id,
                desktop_login_requests.user_id AS request_user_id,
                desktop_login_requests.status,
                desktop_login_requests.expires_at AS request_expires_at,
                desktop_login_requests.consumed_at,
                users.id,
                users.email,
                users.password_hash,
                users.full_name,
                users.role,
                users.plan,
                users.use_count,
                users.use_limit,
                users.is_active,
                users.created_at,
                users.updated_at
            FROM desktop_login_requests
            LEFT JOIN users ON users.id = desktop_login_requests.user_id
            WHERE desktop_login_requests.request_id = ?
            """,
            (cleaned,),
        ).fetchone()

        if row is None:
            raise AuthError("Desktop login request was not found. Reopen the desktop app.")

        expires_at = _from_iso(str(row["request_expires_at"]))
        status_text = str(row["status"])
        if status_text == "pending" and expires_at <= now:
            conn.execute(
                "UPDATE desktop_login_requests SET status = 'expired' WHERE request_id = ?",
                (cleaned,),
            )
            return {
                "status": "expired",
                "expires_at": _to_iso(expires_at),
            }
        if status_text == "pending":
            return {
                "status": "pending",
                "expires_at": _to_iso(expires_at),
            }
        if status_text == "expired" or expires_at <= now:
            raise AuthError("Desktop login request has expired. Reopen the desktop app.")
        if status_text == "consumed" or row["consumed_at"] is not None:
            raise AuthError("Desktop login request has already been used.")
        if status_text != "approved" or row["request_user_id"] is None:
            raise AuthError("Desktop login request is not ready yet.")

        user = _row_to_user(row)
        account = account_payload_for_user(user)
        if not account["can_use_app"]:
            return {
                "status": "approved",
                "account": account,
            }

        if consume_use:
            updated_permissions = _record_use_for_user(
                conn,
                user,
                action,
                metadata_json,
                now_iso,
            )
            account.update(updated_permissions)

        account["launch_granted"] = True
        desktop_session = _create_session_for_user_in_conn(conn, user, now=now)
        account["session_token"] = desktop_session.token
        account["expires_at"] = _to_iso(desktop_session.expires_at)
        conn.execute(
            """
            UPDATE desktop_login_requests
            SET status = 'consumed',
                consumed_at = ?
            WHERE request_id = ?
            """,
            (now_iso, cleaned),
        )
        return {
            "status": "approved",
            "account": account,
        }

# ---------------------------------------------------------------------------
# Cambridge 16 progress tracking
# ---------------------------------------------------------------------------


def _validate_exam_parts(book_number: int, test_number: int, skill: str | None = None) -> str | None:
    if int(book_number) != CAMBRIDGE_BOOK_NUMBER:
        raise AuthError("Only Cambridge IELTS Academic 16 is available.")
    if int(test_number) not in TEST_NUMBERS:
        raise AuthError("Test number must be 1, 2, 3, or 4.")
    if skill is None:
        return None
    normalized_skill = skill.strip().lower()
    if normalized_skill not in SKILLS:
        raise AuthError("Skill must be listening, reading, writing, or speaking.")
    return normalized_skill


def _completion_map(conn: sqlite3.Connection, user_id: int) -> dict[int, dict[str, dict[str, Any]]]:
    rows = conn.execute(
        """
        SELECT test_number, skill, metadata, completed_at
        FROM skill_completions
        WHERE user_id = ?
          AND book_number = ?
        """,
        (user_id, CAMBRIDGE_BOOK_NUMBER),
    ).fetchall()
    completions: dict[int, dict[str, dict[str, Any]]] = {
        test_number: {} for test_number in TEST_NUMBERS
    }
    for row in rows:
        test_number = int(row["test_number"])
        skill = str(row["skill"]).lower()
        if test_number not in completions or skill not in SKILLS:
            continue
        try:
            metadata = json.loads(str(row["metadata"] or "{}"))
        except (TypeError, ValueError, json.JSONDecodeError):
            metadata = {}
        if not isinstance(metadata, dict):
            metadata = {}
        result = metadata.get("result")
        completions[test_number][skill] = {
            "completed_at": str(row["completed_at"]),
            "result": result if isinstance(result, dict) else {},
        }
    return completions


def get_user_progress(user_id: int, db_path: Path | None = None) -> dict[str, Any]:
    init_database(db_path)
    user = get_user_by_id(user_id, db_path)
    if user is None:
        raise AuthError("User was not found.")
    if not user.is_active:
        raise AccessDenied("This account is inactive.")

    with db_connection(db_path) as conn:
        completions = _completion_map(conn, user.id)

    tests: list[dict[str, Any]] = []
    current_test: int | None = None
    for test_number in TEST_NUMBERS:
        previous_complete = test_number == 1 or len(completions[test_number - 1]) == len(SKILLS)
        completed_skills = [skill for skill in SKILLS if skill in completions[test_number]]
        remaining_skills = [skill for skill in SKILLS if skill not in completions[test_number]]
        is_complete = len(completed_skills) == len(SKILLS)
        is_unlocked = bool(previous_complete)
        if is_unlocked and not is_complete and current_test is None:
            current_test = test_number
        tests.append(
            {
                "test_number": test_number,
                "is_unlocked": is_unlocked,
                "is_complete": is_complete,
                "completed_skills": completed_skills,
                "remaining_skills": remaining_skills,
                "skill_results": completions[test_number],
            }
        )

    return {
        "book_number": CAMBRIDGE_BOOK_NUMBER,
        "book_label": "Cambridge IELTS Academic 16",
        "skills": list(SKILLS),
        "tests": tests,
        "current_test": current_test,
        "all_complete": current_test is None,
    }


def get_skill_start_status(
    user_id: int,
    book_number: int,
    test_number: int,
    skill: str,
    db_path: Path | None = None,
) -> dict[str, Any]:
    normalized_skill = _validate_exam_parts(book_number, test_number, skill)
    progress = get_user_progress(user_id, db_path)
    test_status = next(
        item for item in progress["tests"] if int(item["test_number"]) == int(test_number)
    )

    if not test_status["is_unlocked"]:
        previous_test = int(test_number) - 1
        return {
            "allowed": False,
            "reason": f"Test {test_number} is locked. Finish all four skills in Test {previous_test} first.",
            "progress": progress,
        }
    if normalized_skill in test_status["completed_skills"]:
        return {
            "allowed": False,
            "reason": f"{normalized_skill.title()} for Test {test_number} has already been completed and cannot be retaken.",
            "progress": progress,
        }
    available_skill = next(iter(test_status["remaining_skills"]), None)
    if normalized_skill != available_skill:
        return {
            "allowed": False,
            "reason": f"{normalized_skill.title()} is not available.",
            "progress": progress,
        }
    return {
        "allowed": True,
        "reason": "Skill can be started.",
        "progress": progress,
    }


def record_skill_completion(
    user_id: int,
    book_number: int,
    test_number: int,
    skill: str,
    metadata: dict[str, Any] | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    normalized_skill = _validate_exam_parts(book_number, test_number, skill)
    status = get_skill_start_status(user_id, book_number, test_number, normalized_skill, db_path)
    if not status["allowed"]:
        raise AccessDenied(str(status["reason"]))

    now_iso = _to_iso(_utc_now())
    metadata_json = json.dumps(metadata or {}, sort_keys=True)
    init_database(db_path)
    try:
        with db_connection(db_path) as conn:
            conn.execute(
                """
                INSERT INTO skill_completions (
                    user_id,
                    book_number,
                    test_number,
                    skill,
                    metadata,
                    completed_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    int(user_id),
                    int(book_number),
                    int(test_number),
                    normalized_skill,
                    metadata_json,
                    now_iso,
                ),
            )
    except sqlite3.IntegrityError as exc:
        raise AccessDenied(
            f"{normalized_skill.title()} for Test {test_number} has already been completed and cannot be retaken."
        ) from exc

    return get_user_progress(user_id, db_path)
