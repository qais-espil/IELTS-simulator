# ============================================================
# COLAB: Persistent async IELTS Writing Task 1 API for VS Code app
# Run this AFTER your fine-tuned LoRA model and tokenizer are loaded.
# It expects existing variables: model, tokenizer, torch
#
# Flow:
#   VS Code POST /submit -> Colab saves a Drive job and returns job_id
#   VS Code GET /result/{job_id} -> reads the persisted Drive files
# ============================================================

import subprocess
import sys

subprocess.run(
    [
        sys.executable,
        "-m",
        "pip",
        "install",
        "-q",
        "fastapi",
        "uvicorn",
        "pyngrok",
        "nest_asyncio",
        "pydantic",
    ],
    check=True,
)

import json
import os
import queue
import threading
import time
import traceback
import uuid
from datetime import datetime, timezone
from typing import Optional

import nest_asyncio
import torch
import uvicorn
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from pyngrok import ngrok

nest_asyncio.apply()

# ---------------- SETTINGS ----------------
API_KEY = "writing123"
PORT = 8050
MAX_NEW_TOKENS = 250
JOBS_DIR = "/content/drive/MyDrive/ielts_task1_jobs"

# Replace this fake token with your real ngrok authtoken before running.
NGROK_AUTH_TOKEN = "1234567890_RANDOM_FAKE_TOKEN_REPLACE_ME"

REQUIRED_MODEL_NAMES = ("model", "tokenizer")
missing_model_names = [name for name in REQUIRED_MODEL_NAMES if name not in globals()]
if missing_model_names:
    raise RuntimeError(
        "Run this Colab API cell after loading the LoRA model and tokenizer. "
        f"Missing variable(s): {', '.join(missing_model_names)}"
    )

model.eval()
if torch.cuda.is_available():
    torch.cuda.empty_cache()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def mount_drive_if_needed():
    if os.path.isdir("/content/drive/MyDrive"):
        return
    try:
        from google.colab import drive

        drive.mount("/content/drive")
    except Exception as exc:
        raise RuntimeError(
            "Google Drive is required for persistent job storage. "
            "Mount Drive in Colab and run this cell again."
        ) from exc


mount_drive_if_needed()
os.makedirs(JOBS_DIR, exist_ok=True)

# ---------------- JOB FILES ----------------
job_queue: "queue.Queue[str]" = queue.Queue()
queued_job_ids: set[str] = set()
queued_job_ids_lock = threading.Lock()
api_lock = threading.Lock()
worker_thread: Optional[threading.Thread] = None


def job_dir(job_id: str) -> str:
    return os.path.join(JOBS_DIR, job_id)


def job_file(job_id: str, filename: str) -> str:
    return os.path.join(job_dir(job_id), filename)


def atomic_write_json(path: str, data: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp_path = f"{path}.tmp-{uuid.uuid4().hex}"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def read_status(job_id: str) -> dict:
    path = job_file(job_id, "status.json")
    if not os.path.exists(path):
        return {}
    return load_json(path)


def write_status(job_id: str, status: str, **extra):
    existing = read_status(job_id)
    now = utc_now_iso()
    data = {
        "job_id": job_id,
        "status": status,
        "created_at": existing.get("created_at", now),
        "updated_at": now,
    }
    data.update(extra)
    atomic_write_json(job_file(job_id, "status.json"), data)


def queue_job_once(job_id: str) -> bool:
    with queued_job_ids_lock:
        if job_id in queued_job_ids:
            return False
        queued_job_ids.add(job_id)
    job_queue.put(job_id)
    return True


# ---------------- MODEL PROMPT ----------------
SYSTEM_PROMPT = """You are an IELTS Writing Task 1 examiner.
Evaluate the student's response using the official IELTS Writing Task 1 criteria.
Use the task prompt, the visual description, and the student response.
Return the result in the exact format below.

IELTS Writing Task 1 Evaluation

Task Response Score: <score>
Task Response Feedback: <feedback>

Coherence and Cohesion Score: <score>
Coherence and Cohesion Feedback: <feedback>

Lexical Resource Score: <score>
Lexical Resource Feedback: <feedback>

Grammatical Range and Accuracy Score: <score>
Grammatical Range and Accuracy Feedback: <feedback>

Final Band Score: <score>"""


def evaluate_task1_with_model(topic: str, subject: str, image_description: str, content: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"""Task type:
{topic}

Task prompt:
{subject}

Visual description:
{image_description}

Student response:
{content}

Please evaluate this IELTS Writing Task 1 response.""",
        },
    ]

    # GPT-OSS + Unsloth path: use input_ids only.
    input_ids = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
    ).to(model.device)

    input_len = input_ids.shape[-1]
    print(f"[JOB] Input tokens: {input_len}")
    print(f"[JOB] Generating max_new_tokens={MAX_NEW_TOKENS}")

    try:
        with torch.no_grad():
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

            outputs = model.generate(
                input_ids=input_ids,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=False,
                use_cache=True,
                pad_token_id=tokenizer.eos_token_id,
            )

        generated_tokens = outputs[0][input_len:]
        return tokenizer.decode(generated_tokens, skip_special_tokens=True).strip()

    finally:
        for name in ("input_ids", "outputs"):
            try:
                del locals()[name]
            except Exception:
                pass
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


# ---------------- WORKER ----------------
def process_job(job_id: str):
    try:
        input_path = job_file(job_id, "input.json")
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Missing input.json for job {job_id}")

        write_status(job_id, "running")
        data = load_json(input_path)

        with api_lock:
            started = time.time()
            output = evaluate_task1_with_model(
                topic=data["topic"],
                subject=data["subject"],
                image_description=data["image_description"],
                content=data["content"],
            )
            elapsed = round(time.time() - started, 2)

        result = {
            "ok": True,
            "job_id": job_id,
            "status": "done",
            "model_output": output,
            "completed_at": utc_now_iso(),
            "elapsed_seconds": elapsed,
        }
        atomic_write_json(job_file(job_id, "result.json"), result)
        write_status(job_id, "done")
        print(f"[JOB {job_id}] Done in {elapsed}s")
        print(output[:1000])

    except Exception as exc:
        err = traceback.format_exc()
        error_data = {
            "ok": False,
            "job_id": job_id,
            "status": "failed",
            "error": str(exc),
            "traceback": err,
            "failed_at": utc_now_iso(),
        }
        atomic_write_json(job_file(job_id, "error.json"), error_data)
        write_status(job_id, "failed", error=str(exc))
        print(f"[JOB {job_id}] FAILED")
        print(err)


def worker_loop():
    while True:
        job_id = job_queue.get()
        try:
            process_job(job_id)
        finally:
            with queued_job_ids_lock:
                queued_job_ids.discard(job_id)
            job_queue.task_done()


def recover_jobs_on_startup():
    os.makedirs(JOBS_DIR, exist_ok=True)
    recovered = 0
    for entry in os.scandir(JOBS_DIR):
        if not entry.is_dir():
            continue
        job_id = entry.name
        input_path = job_file(job_id, "input.json")
        result_path = job_file(job_id, "result.json")
        if not os.path.exists(input_path):
            continue

        status_data = read_status(job_id)
        status = status_data.get("status")

        if status == "done" and os.path.exists(result_path):
            continue

        if status == "queued":
            if queue_job_once(job_id):
                recovered += 1
            continue

        if status == "running" and not os.path.exists(result_path):
            write_status(job_id, "queued")
            if queue_job_once(job_id):
                recovered += 1
            continue

        if not status and not os.path.exists(result_path):
            write_status(job_id, "queued")
            if queue_job_once(job_id):
                recovered += 1

    print(f"[RECOVERY] Requeued {recovered} job(s).")


def start_worker():
    global worker_thread
    worker_thread = threading.Thread(target=worker_loop, daemon=True)
    worker_thread.start()


# ---------------- FASTAPI ----------------
app = FastAPI(title="IELTS Writing Task 1 Persistent Async API")


class WritingRequest(BaseModel):
    topic: str
    subject: str
    image_description: str
    content: str


def check_key(x_api_key: Optional[str]):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def validate_request(req: WritingRequest):
    required_fields = ("topic", "subject", "image_description", "content")
    missing = [field for field in required_fields if not getattr(req, field, "").strip()]
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing or empty field(s): {', '.join(missing)}",
        )


@app.get("/health")
def health(x_api_key: Optional[str] = Header(default=None)):
    check_key(x_api_key)
    return {
        "ok": True,
        "status": "healthy",
        "worker_running": worker_thread is not None and worker_thread.is_alive(),
        "jobs_directory": JOBS_DIR,
    }


@app.post("/submit")
def submit(req: WritingRequest, x_api_key: Optional[str] = Header(default=None)):
    check_key(x_api_key)
    validate_request(req)

    job_id = str(uuid.uuid4())
    created_at = utc_now_iso()
    os.makedirs(job_dir(job_id), exist_ok=True)

    input_data = {
        "topic": req.topic,
        "subject": req.subject,
        "image_description": req.image_description,
        "content": req.content,
    }
    atomic_write_json(job_file(job_id, "input.json"), input_data)
    atomic_write_json(
        job_file(job_id, "status.json"),
        {
            "job_id": job_id,
            "status": "queued",
            "created_at": created_at,
            "updated_at": created_at,
        },
    )
    queue_job_once(job_id)

    return {
        "ok": True,
        "job_id": job_id,
        "status": "queued",
    }


@app.get("/result/{job_id}")
def result(job_id: str, x_api_key: Optional[str] = Header(default=None)):
    check_key(x_api_key)
    folder = job_dir(job_id)
    if not os.path.isdir(folder):
        raise HTTPException(status_code=404, detail="Job not found.")

    status_data = read_status(job_id)
    status = status_data.get("status")

    if status in ("queued", "running"):
        return {
            "ok": True,
            "job_id": job_id,
            "status": status,
        }

    if status == "done":
        result_path = job_file(job_id, "result.json")
        if os.path.exists(result_path):
            data = load_json(result_path)
            return {
                "ok": True,
                "job_id": job_id,
                "status": "done",
                "model_output": data.get("model_output", ""),
            }

    if status == "failed":
        error_path = job_file(job_id, "error.json")
        if os.path.exists(error_path):
            data = load_json(error_path)
            return {
                "ok": False,
                "job_id": job_id,
                "status": "failed",
                "error": data.get("error", "The model job failed."),
            }
        return {
            "ok": False,
            "job_id": job_id,
            "status": "failed",
            "error": status_data.get("error", "The model job failed."),
        }

    result_path = job_file(job_id, "result.json")
    if os.path.exists(result_path):
        data = load_json(result_path)
        return {
            "ok": True,
            "job_id": job_id,
            "status": "done",
            "model_output": data.get("model_output", ""),
        }

    return {
        "ok": True,
        "job_id": job_id,
        "status": status or "queued",
    }


# ---------------- START SERVER ----------------
recover_jobs_on_startup()
start_worker()


def run_server():
    uvicorn.run(app, host="0.0.0.0", port=PORT)


threading.Thread(target=run_server, daemon=True).start()
time.sleep(3)

ngrok.set_auth_token(NGROK_AUTH_TOKEN)
try:
    ngrok.kill()
except Exception:
    pass

public_url = ngrok.connect(PORT).public_url
print("=" * 60)
print("Public Async Writing API URL:", public_url)
print("Health:", public_url + "/health")
print("Submit:", public_url + "/submit")
print("Result:", public_url + "/result/{job_id}")
print("API key:", API_KEY)
print("Jobs directory:", JOBS_DIR)
print("Mode: persistent_async_model")
print("=" * 60)
