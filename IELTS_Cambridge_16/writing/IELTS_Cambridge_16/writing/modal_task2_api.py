"""Modal API for IELTS Academic Writing Task 2.

Task 2 uses a different input format from Task 1:

    {
        "topic": "IELTS Academic Writing Task 2",
        "subject": "the Task 2 question/instructions",
        "content": "the student's essay",
        "max_new_tokens": 300,
    }

There is intentionally NO image_description field for Task 2.

Architecture
------------
1. Tkinter submits the Task 2 essay once and immediately receives a job ID.
2. A CPU pipeline calls the L4 GPT-OSS 20B + Task 2 LoRA scorer.
3. The L4 call finishes, so the GPU can scale down after the 2-second idle window.
4. The CPU pipeline calls Ollama Cloud with OLLAMA_API_KEY from Modal Secret
   ``custom-secret``.
5. Tkinter polls the same job ID until the final Stage 1 + Stage 2 result is ready.

The Task 2 LoRA must be uploaded into the existing ``ielts-models`` Volume at:
    /task2_lora
which appears inside the container as:
    /models/task2_lora
"""

import modal

APP_NAME = "ielts-writing-task2-api"
MODEL_VOLUME_NAME = "ielts-models"
MODEL_MOUNT_PATH = "/models"
BASE_MODEL_PATH = f"{MODEL_MOUNT_PATH}/base"
TASK2_LORA_PATH = f"{MODEL_MOUNT_PATH}/task2_lora"
MAX_NEW_TOKENS = 300
GPU_SCALEDOWN_SECONDS = 2

OLLAMA_SECRET_NAME = "custom-secret"
OLLAMA_API_KEY_ENV = "OLLAMA_API_KEY"
OLLAMA_CHAT_URL = "https://ollama.com/api/chat"
OLLAMA_MODEL = "gpt-oss:120b"

app = modal.App(APP_NAME)
model_volume = modal.Volume.from_name(MODEL_VOLUME_NAME)

runtime_image = (
    modal.Image.from_registry("docker.io/unsloth/unsloth:latest")
    .entrypoint([])
    .uv_pip_install("fastapi[standard]>=0.115")
)

api_image = modal.Image.debian_slim().pip_install(
    "fastapi[standard]>=0.115",
    "requests>=2.32",
)

TASK2_SYSTEM_PROMPT = """You are an IELTS Academic Writing Task 2 examiner.
Evaluate the student's essay using the official IELTS Writing Task 2 criteria.
Use only the Task 2 question/instructions and the student's essay.
Do not expect or request any chart, image, or image description.
Return the result in the exact format below.

IELTS Writing Task 2 Evaluation

Task Response Score: <score>
Task Response Feedback: <feedback>

Coherence and Cohesion Score: <score>
Coherence and Cohesion Feedback: <feedback>

Lexical Resource Score: <score>
Lexical Resource Feedback: <feedback>

Grammatical Range and Accuracy Score: <score>
Grammatical Range and Accuracy Feedback: <feedback>

Final Band Score: <score>"""

TASK2_STAGE2_PROMPT = """You are Stage 2 of an IELTS Academic Writing Task 2 feedback pipeline.

Stage 1 is an IELTS-specific GPT-OSS 20B + Task 2 LoRA scorer running on Modal.
Its evaluation is authoritative. Do NOT rescore, round, replace, or modify any
Stage 1 score or Stage 1 feedback. Your job is to add detailed teaching help.

Return VALID JSON ONLY. Do not use markdown fences and do not add text outside
of the JSON object.

Return an object with these keys:
{
  "report_title": "IELTS Writing Task 2 Detailed Report",
  "task_type": "Academic Writing Task 2",
  "topic": "the Task 2 question",
  "simple_explanation": {
    "task_response": "plain-language explanation",
    "coherence_and_cohesion": "plain-language explanation",
    "lexical_resource": "plain-language explanation",
    "grammatical_range_and_accuracy": "plain-language explanation"
  },
  "corrected_essay": "the student's essay corrected while preserving meaning and argument",
  "sentence_analysis": [
    {
      "sentence_number": 1,
      "original_sentence": "exact student sentence",
      "status": "good or problematic",
      "problems": ["specific problem"],
      "correction": "corrected sentence",
      "why_better": "clear explanation"
    }
  ],
  "mistakes_by_category": {
    "task_response": [
      {"quoted_text": "exact words", "problem": "problem", "fix": "fix"}
    ],
    "coherence_and_cohesion": [],
    "lexical_resource": [],
    "grammatical_range_and_accuracy": []
  },
  "biggest_score_reducing_mistakes": [
    {"mistake": "mistake", "why_it_hurt": "reason"}
  ],
  "improved_full_essay": "an improved IELTS Task 2 essay of at least 250 words",
  "practical_advice": ["specific advice"]
}

Rules:
- Quote the student's exact words when identifying mistakes.
- Judge whether the essay addresses all parts of the Task 2 question.
- Do not invent a new band score.
- Do not change Stage 1 scores or feedback.
- Make corrected_essay and improved_full_essay complete, usable essays.
- improved_full_essay must contain at least 250 words.
- There is no visual/image input for Task 2.

TASK 2 QUESTION
{subject}

STUDENT ESSAY
{essay}

AUTHORITATIVE STAGE 1 EVALUATION - DO NOT ALTER
{modal_output}
"""


@app.cls(
    image=runtime_image,
    gpu="L4",
    cpu=4,
    memory=16384,
    timeout=600,
    startup_timeout=1200,
    max_containers=1,
    min_containers=0,
    buffer_containers=0,
    scaledown_window=GPU_SCALEDOWN_SECONDS,
    volumes={MODEL_MOUNT_PATH: model_volume},
)
class Task2Model:
    @modal.enter()
    def load_model(self):
        from pathlib import Path

        from peft import PeftModel
        from unsloth import FastModel

        if not Path(BASE_MODEL_PATH, "config.json").is_file():
            raise RuntimeError(f"Base model is missing from {BASE_MODEL_PATH}.")
        if not Path(TASK2_LORA_PATH, "adapter_config.json").is_file():
            raise RuntimeError(
                f"Task 2 LoRA adapter is missing from {TASK2_LORA_PATH}. "
                "Upload the Task 2 LoRA folder to the ielts-models Volume at /task2_lora."
            )

        self.model, self.tokenizer = FastModel.from_pretrained(
            model_name=BASE_MODEL_PATH,
            max_seq_length=2048,
            load_in_4bit=True,
        )
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = PeftModel.from_pretrained(self.model, TASK2_LORA_PATH)
        self.model.eval()

    @modal.method()
    def evaluate(self, payload: dict) -> dict:
        import torch

        # Task 2 input is deliberately different from Task 1.
        # It has topic + subject + content and NO image_description.
        required_fields = ("topic", "subject", "content")
        missing = [field for field in required_fields if not payload.get(field)]
        if missing:
            raise ValueError(f"Missing required Task 2 field(s): {', '.join(missing)}")

        messages = [
            {"role": "system", "content": TASK2_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Task type:\n{payload['topic']}\n\n"
                    f"Task 2 question/instructions:\n{payload['subject']}\n\n"
                    f"Student essay:\n{payload['content']}\n\n"
                    "Please evaluate this IELTS Academic Writing Task 2 essay."
                ),
            },
        ]

        input_ids = self.tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
        ).to(self.model.device)
        input_length = input_ids.shape[-1]
        max_new_tokens = min(
            max(int(payload.get("max_new_tokens", MAX_NEW_TOKENS)), 1),
            MAX_NEW_TOKENS,
        )

        with torch.inference_mode():
            outputs = self.model.generate(
                input_ids=input_ids,
                attention_mask=torch.ones_like(input_ids),
                max_new_tokens=max_new_tokens,
                do_sample=False,
                use_cache=True,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        evaluation = self.tokenizer.decode(
            outputs[0][input_length:], skip_special_tokens=True
        ).strip()
        if not evaluation:
            raise RuntimeError("The Task 2 model returned an empty evaluation.")

        return {
            "evaluation": evaluation,
            "model": "unsloth/gpt-oss-20b-unsloth-bnb-4bit + IELTS Task 2 LoRA",
        }


def _parse_json_object(raw: str) -> dict:
    import json
    import re

    text = (raw or "").strip()
    if not text:
        raise ValueError("Ollama Cloud returned an empty response.")

    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
        if fenced:
            value = json.loads(fenced.group(1))
        else:
            obj = re.search(r"(\{.*\})", text, re.DOTALL)
            if not obj:
                raise ValueError("Ollama Cloud response did not contain a JSON object.")
            value = json.loads(obj.group(1))

    if not isinstance(value, dict):
        raise ValueError("Ollama Cloud returned JSON that is not an object.")
    return value


@app.function(
    image=api_image,
    secrets=[modal.Secret.from_name(OLLAMA_SECRET_NAME)],
    min_containers=0,
    scaledown_window=2,
    timeout=1800,
)
def run_task2_pipeline(payload: dict) -> dict:
    """Run Task 2 Stage 1 on L4, then Stage 2 on Ollama Cloud from CPU."""
    import os

    import requests

    stage1 = Task2Model().evaluate.remote(payload)
    stage1_output = str(stage1.get("evaluation") or "").strip()
    if not stage1_output:
        raise RuntimeError("Task 2 Stage 1 returned an empty evaluation.")

    result = dict(stage1)

    # Preserve a valid Stage 1 evaluation even if Stage 2 fails.
    try:
        api_key = os.environ[OLLAMA_API_KEY_ENV].strip()
        if not api_key:
            raise RuntimeError(f"{OLLAMA_API_KEY_ENV} is empty in Modal Secret.")

        prompt = (
            TASK2_STAGE2_PROMPT
            .replace("{subject}", str(payload["subject"]))
            .replace("{essay}", str(payload["content"]))
            .replace("{modal_output}", stage1_output)
        )

        response = requests.post(
            OLLAMA_CHAT_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": OLLAMA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=900,
        )
        response.raise_for_status()
        body = response.json()
        message = body.get("message") if isinstance(body, dict) else None
        raw_report = message.get("content") if isinstance(message, dict) else None
        detailed_report = _parse_json_object(str(raw_report or ""))

        result.update(
            {
                "detailed_report": detailed_report,
                "stage2_model": OLLAMA_MODEL,
                "stage2_provider": "Ollama Cloud",
            }
        )
    except Exception as exc:
        result.update(
            {
                "detailed_report": None,
                "stage2_model": OLLAMA_MODEL,
                "stage2_provider": "Ollama Cloud",
                "stage2_error": f"{type(exc).__name__}: {exc}",
            }
        )

    return result


@app.function(
    image=api_image,
    min_containers=0,
    scaledown_window=2,
    timeout=300,
)
@modal.asgi_app()
def task2model_evaluate():
    """CPU-only Task 2 web API used by the Windows/Tkinter client."""
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import JSONResponse

    web_app = FastAPI(title="IELTS Writing Task 2 Modal API")

    def validate_submit_payload(payload: dict) -> None:
        required_fields = ("topic", "subject", "content")
        missing = [field for field in required_fields if not payload.get(field)]
        if missing:
            raise HTTPException(
                status_code=422,
                detail=f"Missing required Task 2 field(s): {', '.join(missing)}",
            )

    def spawn_job(payload: dict) -> dict:
        validate_submit_payload(payload)
        call = run_task2_pipeline.spawn(payload)
        return {"ok": True, "status": "queued", "job_id": call.object_id}

    @web_app.get("/health")
    def health() -> dict:
        return {
            "ok": True,
            "service": APP_NAME,
            "input_format": ["topic", "subject", "content"],
            "gpu_scaledown_seconds": GPU_SCALEDOWN_SECONDS,
            "task2_lora_path": TASK2_LORA_PATH,
            "stage2": "Ollama Cloud server-side",
            "stage2_model": OLLAMA_MODEL,
        }

    @web_app.post("/")
    def submit_root(payload: dict) -> dict:
        return spawn_job(payload)

    @web_app.post("/submit")
    def submit(payload: dict) -> dict:
        return spawn_job(payload)

    @web_app.get("/result/{job_id}")
    def result(job_id: str):
        try:
            call = modal.FunctionCall.from_id(job_id)
        except Exception as exc:
            raise HTTPException(status_code=404, detail=f"Unknown job ID: {exc}") from exc

        try:
            value = call.get(timeout=0)
        except TimeoutError:
            return JSONResponse(
                status_code=202,
                content={"ok": True, "status": "running", "job_id": job_id},
            )
        except Exception as exc:
            return {
                "ok": False,
                "status": "failed",
                "job_id": job_id,
                "error": f"{type(exc).__name__}: {exc}",
            }

        if not isinstance(value, dict):
            return {
                "ok": False,
                "status": "failed",
                "job_id": job_id,
                "error": "Task 2 pipeline returned a non-object result.",
            }

        return {"ok": True, "status": "done", "job_id": job_id, **value}

    return web_app
