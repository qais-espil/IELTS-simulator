from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from auth_portal.auth_service import AuthError, send_verification_email, validate_allowed_signup_email


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Send a test IELTS Simulator verification email using the configured SMTP settings."
    )
    parser.add_argument("email", help="Recipient email address to receive the test code")
    args = parser.parse_args()

    try:
        recipient = validate_allowed_signup_email(args.email)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
        send_verification_email(recipient, "123456", expires_at)
    except AuthError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Sent a test verification code to {recipient}.")
    print("Use code 123456 only for this SMTP test message.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
