# IELTS Simulator

This repo contains the IELTS simulator apps plus a separate auth module in `auth_portal/`.

## Auth entry points

Run the Streamlit access portal:

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

Run the optional backend API for hosted desktop auth:

```powershell
uvicorn auth_portal.api_server:app --reload --host 127.0.0.1 --port 8000
```

Run the gated desktop sequence:

```powershell
python special_ielts_sequence.py
```

For local setup, copy `.env.example` to `.env` and fill in local values. Do not commit `.env`, SQLite databases, or logs.
