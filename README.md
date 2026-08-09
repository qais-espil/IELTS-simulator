# IELTS Simulator

This repo contains the IELTS simulator apps plus a separate auth module in `auth_portal/`.

## Auth entry points

Run the Streamlit access portal:

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

Signup now requires an email verification code and only accepts strict Gmail, Hotmail, or Outlook addresses. Gmail usernames must be 6-30 letters, numbers, or periods; Hotmail/Outlook usernames may use letters, numbers, periods, underscores, or hyphens. Configure the `IELTS_SMTP_*` settings in `.env` or your deployment environment before opening registration. For Gmail, use `smtp.gmail.com` with either port `587` and STARTTLS, or port `465` with SSL when port 587 is blocked. Use a Google App Password instead of your normal password. You can test the setup with `python .\auth_portal\check_email_setup.py your-test-email@gmail.com`.

Build the Windows desktop download:

```powershell
pip install -r requirements.txt pyinstaller
python auth_portal\build_desktop_exe.py `
  --portal-url "https://your-streamlit-site.example.com" `
  --api-url "https://your-auth-api.example.com"
```

After the user creates an account, the Streamlit portal serves a personalized
`ielts-simulator.zip`. When extracted, it contains an `ielts-simulator` folder
with `IELTSCambridge16Desktop.exe` and an `answers` folder. Speaking reports are
stored under `answers\test1`, `answers\test2`, `answers\test3`, and
`answers\test4` as those tests are completed. You can set `IELTS_DESKTOP_EXE_PATH`
to publish a different local `.exe` inside the zip. For Streamlit Cloud or any
deployment where `dist\` is not included, upload the `.exe` as a release asset
or direct-download file and set `IELTS_DESKTOP_EXE_URL` to that direct `.exe`
URL. The portal no longer downloads a source-code ZIP and does not offer a
Streamlit login form.

Run the optional backend API for hosted desktop auth:

```powershell
uvicorn auth_portal.api_server:app --reload --host 127.0.0.1 --port 8000
```

Run the gated desktop sequence:

```powershell
python special_ielts_sequence.py
```

## Local development files

For local setup, copy `.env.example` to `.env` and fill in local values. A local Python environment may be created as `.venv-local/`, for example:

```powershell
py -3.12 -m venv .venv-local
.\.venv-local\Scripts\python.exe -m pip install -r requirements.txt pyinstaller
```

The `.env` file and `.venv-local/` directory are local-only and are excluded by `.gitignore`. Do not commit virtual environments, credentials, SQLite databases, logs, build output, or downloaded test data.
