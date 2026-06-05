# Auth Changes Applied

## Completed

- Kept auth code in the root-level `auth_portal/` folder.
- Removed committed runtime/secrets artifacts from the packaged repo:
  - `.env`
  - `auth_portal/data/auth.sqlite`
  - Streamlit log files
  - `__pycache__/` and `*.pyc`
- Rewrote `.gitignore` so secrets, local databases, logs, and generated files stay out of git.
- Replaced the desktop token/manual pairing flow with personalized desktop downloads:
  - The user creates an account in Streamlit.
  - Streamlit attaches a desktop session to the downloaded `.exe`.
  - Tkinter reads the embedded session and opens automatically.
- Removed desktop credential entry, saved desktop tokens, and manual pairing-code UI from the Tkinter flow.
- Added optional FastAPI endpoints for hosted auth/session validation.
- Updated Streamlit so it stores the newly created user in Streamlit session state until the personalized download is delivered.
- Made free-quota consumption atomic so two launches cannot both spend the final free use.
- Added manual upgrade helper: `set_user_plan(email, "paid")`.
- Added `auth_portal/entrypoint_gate.py` and patched direct simulator scripts so direct launches are gated.
- Removed hardcoded service credentials found in speaking scripts; they now read from environment variables.
- Added/updated tests for quota, paid plans, personalized desktop downloads, Tkinter gate, and API flow.
- Replaced the Streamlit source-code ZIP download with a signed-in `.exe` download flow backed by `auth_portal/build_desktop_exe.py`.
- Updated the portal to account-creation only: users create an account, download a personalized `.exe`, and the Tkinter app auto-opens from the embedded desktop session without a Streamlit login form.

## Common Run Commands

```powershell
pip install -r auth_portal\requirements.txt
streamlit run auth_portal\streamlit_app.py
```

```powershell
uvicorn auth_portal.api_server:app --reload --host 127.0.0.1 --port 8000
```

```powershell
python special_ielts_sequence.py
```
