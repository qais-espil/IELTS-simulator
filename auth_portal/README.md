# IELTS Auth Portal

`auth_portal/` contains the Streamlit account portal, account-seat enforcement, personalized desktop downloads, optional FastAPI backend, and Cambridge 16 progress tracking.

## What is implemented

- Streamlit account creation only; Streamlit does not expose a user login form.
- Signup accepts only strict @gmail.com, @hotmail.com, and @outlook.com addresses with provider-specific username rules.
- Signup requires a one-time email verification code before the account is created.
- A 20-seat account capacity. One registered account uses one seat.
- Seat status shown before signup.
- Signup blocked when all 20 seats are used.
- Local SQLite auth storage for development and small prototypes.
- Password hashing with PBKDF2.
- Personalized desktop downloads:
  - The user creates an account in Streamlit.
  - Streamlit attaches a desktop session token to that user's `.exe` download.
  - The Tkinter app reads that embedded session and opens automatically.
- Progress tracking for Cambridge IELTS Academic 16 tests and skills.
- A native desktop Results view with per-test skill scores, estimated bands, completion dates, and speaking-feedback access.
- A desktop Report Status UI preview for Writing and Speaking delivery states and future Word download/open actions.
- Optional FastAPI backend so downloaded desktop apps can use a hosted auth/progress service.
- Account-specific desktop download button that serves a prebuilt Windows `.exe` only.

The desktop app does not ask for credentials directly, does not use manual pairing codes, and does not send the user back to Streamlit to log in.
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

For Streamlit Cloud, GitHub deployments, or any host that does not include your
local `dist\` folder, upload `IELTSCambridge16Desktop.exe` somewhere that offers
a direct download link, then set:

```powershell
$env:IELTS_DESKTOP_EXE_URL="https://your-download-host.example.com/IELTSCambridge16Desktop.exe"
```

GitHub Releases work well for this: create a release, attach
`dist\IELTSCambridge16Desktop.exe`, and use the release asset URL as a Streamlit
secret named `IELTS_DESKTOP_EXE_URL`.

If no `.exe` is available, users see a "not published yet" message instead
of receiving project source files.

## Run the Streamlit portal

From the repo root:

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

The portal lets users create an account, view seat availability, and download a personalized Windows desktop `.exe`.

Before account creation works in Streamlit or the API, configure SMTP so the app can send the verification code. For local development, copy `.env.example` to `.env` and fill these values:

```powershell
Copy-Item .env.example .env
notepad .env
```

For Gmail, use these values and replace the username/from email/password with your real sender account and Google App Password:

```text
IELTS_SMTP_HOST=smtp.gmail.com
IELTS_SMTP_PORT=587
IELTS_SMTP_USERNAME=your-email@gmail.com
IELTS_SMTP_PASSWORD=your-16-character-google-app-password
IELTS_SMTP_FROM_EMAIL=your-email@gmail.com
IELTS_SMTP_FROM_NAME=IELTS Simulator
IELTS_SMTP_STARTTLS=1
```

Then test email delivery before running Streamlit:

```powershell
python .\auth_portal\check_email_setup.py your-test-email@gmail.com
```

The verification step is what prevents a user from continuing with an address they cannot receive mail for.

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
2. Tkinter reads the embedded desktop session from the downloaded `.exe`.
3. Tkinter validates that session with the local auth database or hosted API.
4. Tkinter loads Cambridge IELTS Academic 16 progress.
5. Tkinter enforces test/skill locks and writes completion progress.
```

## Environment variables

Copy `.env.example` from the repo root and fill in local-only values.

```powershell
$env:IELTS_AUTH_DB_PATH="C:\path\to\auth.sqlite"
$env:IELTS_AUTH_PORTAL_URL="http://localhost:8501"
$env:IELTS_AUTH_API_URL=""
$env:IELTS_DESKTOP_EXE_PATH="C:\path\to\IELTSCambridge16Desktop.exe"
$env:IELTS_DESKTOP_EXE_URL=""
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
