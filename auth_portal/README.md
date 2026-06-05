# IELTS Auth Portal

`auth_portal/` contains the Streamlit account portal, account-seat enforcement, browser-based desktop authorization, optional FastAPI backend, and Cambridge 16 progress tracking.

## What is implemented

- Streamlit login and account creation.
- A 20-seat account capacity. One registered account uses one seat.
- Seat status shown before signup.
- Signup blocked when all 20 seats are used.
- Local SQLite auth storage for development and small prototypes.
- Password hashing with PBKDF2.
- Browser-based desktop handoff:
  - Tkinter creates a short-lived desktop login request.
  - Tkinter opens the Streamlit portal with `?desktop_login=<request-id>`.
  - The user logs in or creates an account in Streamlit.
  - Streamlit approves the waiting desktop request.
  - Tkinter detects approval and continues automatically.
- Desktop session token returned after browser-login approval so the Tkinter app can write progress.
- Progress tracking for Cambridge IELTS Academic 16 tests and skills.
- Optional FastAPI backend so downloaded desktop apps can use a hosted auth/progress service.
- Signed-in desktop download button that serves a prebuilt Windows `.exe` only.

The desktop app does not ask for credentials directly and does not use manual pairing codes.
The portal does not download source-code bundles.

## Recommended architecture

For local development, Streamlit and Tkinter can share the same SQLite database:

```text
Streamlit portal -> auth_service.py -> local SQLite
Tkinter app      -> auth_service.py -> same local SQLite
```

For production/downloaded desktop apps, use the API server as the shared authority:

```text
Streamlit portal -> hosted auth database
Tkinter app      -> FastAPI auth/progress API -> same hosted database
```

Set these for deployed downloads:

```powershell
$env:IELTS_AUTH_PORTAL_URL="https://your-streamlit-site.example.com"
$env:IELTS_AUTH_API_URL="https://your-auth-api.example.com"
```

## Build the Windows desktop executable

Build the Tkinter desktop app before publishing the Streamlit portal download:

```powershell
pip install -r requirements.txt pyinstaller
python auth_portal\build_desktop_exe.py `
  --portal-url "https://your-streamlit-site.example.com" `
  --api-url "https://your-auth-api.example.com"
```

By default, the build writes:

```text
dist\IELTSCambridge16Desktop.exe
```

The Streamlit portal looks for that file first, then
`auth_portal\downloads\IELTSCambridge16Desktop.exe`. You can override the location
with:

```powershell
$env:IELTS_DESKTOP_EXE_PATH="C:\path\to\IELTSCambridge16Desktop.exe"
```

If no `.exe` is available, logged-in users see a "not published yet" message instead
of receiving project source files.

## Run the Streamlit portal

From the repo root:

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

The portal lets users create an account, log in, view seat availability, download the Windows desktop `.exe`, view Cambridge 16 progress, and authorize a waiting desktop launch.

## Run the FastAPI auth/progress server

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
GET  /progress
POST /progress/complete-skill
POST /usage/consume
```

## Desktop flow

```text
1. User opens the Tkinter simulator.
2. Tkinter creates a short-lived desktop login request.
3. Tkinter opens Streamlit with ?desktop_login=<request-id>.
4. User logs in or creates an account in Streamlit.
5. Streamlit approves the desktop login request.
6. Tkinter receives approval and a desktop session token.
7. Tkinter loads Cambridge IELTS Academic 16 progress.
8. Tkinter enforces test/skill locks and writes completion progress.
```

## Environment variables

Copy `.env.example` from the repo root and fill in local-only values.

```powershell
$env:IELTS_AUTH_DB_PATH="C:\path\to\auth.sqlite"
$env:IELTS_AUTH_PORTAL_URL="http://localhost:8501"
$env:IELTS_AUTH_API_URL=""
$env:IELTS_DESKTOP_EXE_PATH="C:\path\to\IELTSCambridge16Desktop.exe"
```

Development-only bypass:

```powershell
$env:IELTS_AUTH_DISABLE_GATE="1"
```

Do not set `IELTS_AUTH_DISABLE_GATE=1` in production builds.

## Tests

```powershell
python -m unittest discover -s auth_portal\tests -v
```
