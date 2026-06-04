# IELTS Auth Portal

`auth_portal/` contains the login, permission, quota, and browser-based desktop authorization flow for the IELTS simulator.

## What is implemented

- Streamlit login and account creation.
- Local SQLite auth storage for development and small prototypes.
- Password hashing with PBKDF2.
- A NordVPN-style desktop handoff:
  - The desktop app opens a small waiting dialog.
  - The dialog opens the Streamlit portal in the browser.
  - The user enters credentials in Streamlit.
  - Streamlit approves the waiting desktop request.
  - The desktop app continues automatically.
- A 20-use free quota for free accounts.
- Atomic free-quota consumption to avoid double-spending the last launch.
- Optional FastAPI backend so the desktop app can call a hosted auth service instead of reading a local SQLite file.
- A central `entrypoint_gate` helper for direct simulator scripts.

The desktop app no longer asks for credentials directly, no longer uses manual pairing codes, and no longer saves a desktop session token.

## Recommended Architecture

For local development, Streamlit and Tkinter can share the same SQLite database:

```text
Streamlit portal -> auth_service.py -> local SQLite
Tkinter app      -> auth_service.py -> same local SQLite
```

For production, use the API server as the shared authority:

```text
Streamlit portal -> auth_service.py / hosted database
Tkinter app      -> FastAPI auth API -> hosted database
```

Set this only when using the hosted/FastAPI auth API:

```powershell
$env:IELTS_AUTH_API_URL="https://your-auth-api.example.com"
```

If `IELTS_AUTH_API_URL` is empty, the desktop app falls back to the local development database.

## Run the Streamlit Portal

From the repo root:

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

The portal lets users create an account, log in, view quota, and authorize a waiting desktop launch.

## Run the FastAPI Auth Server

```powershell
pip install -r auth_portal\requirements.txt
uvicorn auth_portal.api_server:app --reload --host 127.0.0.1 --port 8000
```

Useful endpoints:

```text
GET  /health
POST /auth/signup
POST /auth/login
GET  /auth/session
POST /auth/logout
POST /desktop-login/create
POST /desktop-login/consume
POST /usage/consume
```

The desktop client uses `/desktop-login/create` and `/desktop-login/consume` when `IELTS_AUTH_API_URL` is set.

## Desktop Flow

The desktop flow works like this:

```text
1. User opens the Tkinter simulator.
2. Tkinter creates a short-lived desktop login request.
3. Tkinter opens Streamlit with ?desktop_login=<request-id>.
4. User logs in or creates an account in Streamlit.
5. Streamlit approves the desktop login request.
6. Tkinter detects approval, consumes one free use if needed, and starts the simulator.
```

## Environment Variables

Copy `.env.example` from the repo root and fill in local-only values.

Common variables:

```powershell
$env:IELTS_AUTH_DB_PATH="C:\path\to\auth.sqlite"
$env:IELTS_AUTH_PORTAL_URL="http://localhost:8501"
$env:IELTS_AUTH_API_URL=""
$env:IELTS_UPGRADE_URL="https://example.com/upgrade"
```

Development-only bypass:

```powershell
$env:IELTS_AUTH_DISABLE_GATE="1"
```

Do not set `IELTS_AUTH_DISABLE_GATE=1` in production builds.

## Manual Upgrade Helper

Until a payment provider is connected, you can manually upgrade an account from Python:

```python
from auth_portal.auth_service import set_user_plan

set_user_plan("student@example.com", "paid")
```

## Repo Hygiene

Do not commit:

```text
.env
auth_portal/data/
*.sqlite
*.log
__pycache__/
```
