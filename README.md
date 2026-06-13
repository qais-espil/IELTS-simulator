# IELTS Simulator

This repo contains the IELTS simulator apps plus a separate auth module in `auth_portal/`.

## Auth entry points

Run the Streamlit access portal:

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

Build the Windows desktop download:

```powershell
pip install -r requirements.txt pyinstaller
python auth_portal\build_desktop_exe.py `
  --portal-url "https://your-streamlit-site.example.com" `
  --api-url "https://your-auth-api.example.com"
```

The Streamlit portal serves a personalized `dist\IELTSCambridge16Desktop.exe` after
the user creates an account. You can also set `IELTS_DESKTOP_EXE_PATH` to another
`.exe` location. The portal no longer downloads a source-code ZIP and does not
offer a Streamlit login form.

Run the optional backend API for hosted desktop auth:

```powershell
uvicorn auth_portal.api_server:app --reload --host 127.0.0.1 --port 8000
```

Run the gated desktop sequence:

```powershell
python special_ielts_sequence.py
```

For local setup, copy `.env.example` to `.env` and fill in local values. Do not commit `.env`, SQLite databases, or logs.
