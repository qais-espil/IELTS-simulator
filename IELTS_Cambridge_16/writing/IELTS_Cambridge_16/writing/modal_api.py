"""Modal API for IELTS Writing Task 1.

Architecture
------------
1. The desktop sends the essay once and receives a Modal job ID immediately.
2. A CPU pipeline function calls the L4 GPT-OSS 20B + IELTS LoRA scorer.
3. As soon as Stage 1 returns, the L4 is idle and can scale down (2-second window).
4. The same CPU pipeline then calls Ollama Cloud using a Modal Secret.
5. The desktop polls the same job ID until both stages are finished.

The Ollama API key never needs to exist on the student's Windows computer.
Create a Modal secret named ``custom-secret`` containing:

    OLLAMA_API_KEY=<your Ollama Cloud API key>

Deploy with:
    python -m modal deploy IELTS_Cambridge_16/writing/modal_api.py
"""

import modal


APP_NAME = "ielts-writing-task1-api"
MODEL_VOLUME_NAME = "ielts-models"
MODEL_MOUNT_PATH = "/models"
BASE_MODEL_PATH = f"{MODEL_MOUNT_PATH}/base"
LORA_PATH = f"{MODEL_MOUNT_PATH}/lora"
MAX_NEW_TOKENS = 250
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


STAGE2_PROMPT = """You are Stage 2 of an IELTS Academic Writing Task 1 feedback pipeline.

Stage 1 is an IELTS-specific GPT-OSS 20B + LoRA scorer running on Modal.
Its evaluation is authoritative. Do NOT rescore, round, replace, or modify any
Stage 1 score or Stage 1 feedback. Your job is to add detailed teaching help.

Return VALID JSON ONLY. Do not use markdown fences and do not add text outside
of the JSON object.

Return an object with these keys:
{
  "report_title": "IELTS Writing Task 1 Detailed Report",
  "task_type": "Academic Writing Task 1",
  "topic": "the task prompt",
  "simple_explanation": {
    "task_response": "plain-language explanation",
    "coherence_and_cohesion": "plain-language explanation",
    "lexical_resource": "plain-language explanation",
    "grammatical_range_and_accuracy": "plain-language explanation"
  },
  "corrected_essay": "the student's essay corrected while preserving meaning",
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
  "improved_full_essay": "an improved IELTS Task 1 essay of at least 150 words",
  "practical_advice": ["specific advice"]
}

Rules:
- Quote the student's exact words when identifying mistakes.
- Use the task prompt and visual description to check factual accuracy.
- Do not invent a new band score.
- Do not change Stage 1 scores or feedback.
- Make corrected_essay and improved_full_essay complete, usable essays.
- improved_full_essay must contain at least 150 words.

TASK PROMPT
{subject}

VISUAL DESCRIPTION
{image_description}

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
class IELTSModel:
    @modal.enter()
    def load_model(self):
        """Load the 4-bit base model and IELTS LoRA once per L4 container."""
        from pathlib import Path

        from peft import PeftModel
        from unsloth import FastModel

        if not Path(BASE_MODEL_PATH, "config.json").is_file():
            raise RuntimeError(f"Base model is missing from {BASE_MODEL_PATH}.")
        if not Path(LORA_PATH, "adapter_config.json").is_file():
            raise RuntimeError(f"LoRA adapter is missing from {LORA_PATH}.")

        self.model, self.tokenizer = FastModel.from_pretrained(
            model_name=BASE_MODEL_PATH,
            max_seq_length=2048,
            load_in_4bit=True,
        )
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = PeftModel.from_pretrained(self.model, LORA_PATH)
        self.model.eval()

    @modal.method()
    def evaluate(self, payload: dict) -> dict:
        """Run Stage 1 on the L4 GPU."""
        import torch

        required_fields = ("subject", "image_description", "content")
        missing = [field for field in required_fields if not payload.get(field)]
        if missing:
            raise ValueError(f"Missing required field(s): {', '.join(missing)}")

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Task type:\n{payload.get('topic', 'Writing Task 1')}\n\n"
                    f"Task prompt:\n{payload['subject']}\n\n"
                    f"Visual description:\n{payload['image_description']}\n\n"
                    f"Student response:\n{payload['content']}\n\n"
                    "Please evaluate this IELTS Writing Task 1 response."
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
            raise RuntimeError("The model returned an empty evaluation.")

        return {
            "evaluation": evaluation,
            "model": "unsloth/gpt-oss-20b-unsloth-bnb-4bit + IELTS Task 1 LoRA",
        }


def _parse_json_object(raw: str) -> dict:
    """Parse Ollama's JSON-only response, tolerating accidental code fences."""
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
def run_task1_pipeline(payload: dict) -> dict:
    """Run Stage 1 on L4, then Stage 2 on Ollama Cloud from a CPU container.

    The L4 call ends before the Ollama HTTP request starts. That means the L4
    can scale down while Stage 2 is still being generated.
    """
    import os

    import requests

    stage1 = IELTSModel().evaluate.remote(payload)
    modal_output = str(stage1.get("evaluation") or "").strip()
    if not modal_output:
        raise RuntimeError("Stage 1 returned an empty evaluation.")

    result = dict(stage1)

    # Stage 2 failure must never erase a valid Stage 1 evaluation.
    try:
        api_key = os.environ[OLLAMA_API_KEY_ENV].strip()
        if not api_key:
            raise RuntimeError(f"{OLLAMA_API_KEY_ENV} is empty in Modal Secret.")

        prompt = (
            STAGE2_PROMPT
            .replace("{subject}", str(payload["subject"]))
            .replace("{image_description}", str(payload.get("image_description", "")))
            .replace("{essay}", str(payload["content"]))
            .replace("{modal_output}", modal_output)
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


# ---------------------------------------------------------------------------
# Short-lived HTTP API
# ---------------------------------------------------------------------------
# POST / or /submit      -> returns the CPU pipeline call ID immediately.
# GET /result/{job_id}   -> 202 while the pipeline is running, then the final
#                           Stage 1 + Stage 2 result.


@app.function(
    image=api_image,
    min_containers=0,
    scaledown_window=2,
    timeout=300,
)
@modal.asgi_app()
def ieltsmodel_evaluate():
    """CPU-only web API used by the Windows/Tkinter client."""
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import JSONResponse

    web_app = FastAPI(title="IELTS Writing Task 1 Modal API")

    def validate_submit_payload(payload: dict) -> None:
        required_fields = ("subject", "image_description", "content")
        missing = [field for field in required_fields if not payload.get(field)]
        if missing:
            raise HTTPException(
                status_code=422,
                detail=f"Missing required field(s): {', '.join(missing)}",
            )

    def spawn_job(payload: dict) -> dict:
        validate_submit_payload(payload)
        call = run_task1_pipeline.spawn(payload)
        return {
            "ok": True,
            "status": "queued",
            "job_id": call.object_id,
        }

    @web_app.get("/health")
    def health() -> dict:
        return {
            "ok": True,
            "service": APP_NAME,
            "gpu_scaledown_seconds": GPU_SCALEDOWN_SECONDS,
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
            raise HTTPException(
                status_code=404,
                detail=f"Unknown job ID: {exc}",
            ) from exc

        try:
            value = call.get(timeout=0)
        except TimeoutError:
            return JSONResponse(
                status_code=202,
                content={
                    "ok": True,
                    "status": "running",
                    "job_id": job_id,
                },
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
                "error": "Pipeline job returned a non-object result.",
            }

        return {
            "ok": True,
            "status": "done",
            "job_id": job_id,
            **value,
        }

    return web_app
