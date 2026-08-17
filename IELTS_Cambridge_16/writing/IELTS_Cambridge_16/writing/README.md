# Cambridge 16 Writing

This package contains Cambridge IELTS 16 Academic Writing Tests 1-4.

## Evaluation architecture

Both writing tasks now use Modal. There is no Task 1 or Task 2 tunnel/notebook server dependency.

### Task 1 input

Task 1 keeps its existing input format:

```json
{
  "topic": "Task 1",
  "subject": "question/instructions",
  "image_description": "text description of the visual",
  "content": "student answer"
}
```

Task 1 flow:

```text
Tkinter -> Modal job ID -> L4 GPT-OSS 20B + Task 1 LoRA
        -> L4 becomes idle and can scale down
        -> Modal CPU -> Ollama Cloud gpt-oss:120b
        -> Tkinter polls the same job ID -> feedback/report
```

Deploy Task 1:

```powershell
python -m modal deploy .\IELTS_Cambridge_16\writing\modal_api.py
```

### Task 2 input (different from Task 1)

Task 2 deliberately has NO `image_description` field:

```json
{
  "topic": "IELTS Academic Writing Task 2",
  "subject": "Task 2 question/instructions",
  "content": "student essay"
}
```

Task 2 flow:

```text
Tkinter -> Modal Task 2 job ID -> L4 GPT-OSS 20B + Task 2 LoRA
        -> L4 becomes idle and can scale down
        -> Modal CPU -> Ollama Cloud gpt-oss:120b
        -> Tkinter polls the same job ID -> feedback/report
```

The Task 2 Modal code is:

```text
modal_task2_api.py
```

The expected deployed endpoint in `ielts_writing_simulator.py` is:

```text
https://moonlit101--ielts-writing-task2-api-task2model-evaluate.modal.run
```

## Task 2 LoRA setup

The Task 2 adapter is expected in the existing Modal Volume `ielts-models` at:

```text
/task2_lora
```

Because the Volume is mounted at `/models`, the GPU sees it as:

```text
/models/task2_lora
```

The adapter directory must contain `adapter_config.json` and its adapter weight file(s).

After downloading the Task 2 LoRA folder from the shared Google Drive folder to your Windows PC, upload it with:

```powershell
.\.venv\Scripts\python.exe -m modal volume put ielts-models "C:\PATH\TO\ielts_gptoss_lora" /task2_lora
```

Verify:

```powershell
.\.venv\Scripts\python.exe -m modal volume ls ielts-models /task2_lora
```

Then deploy Task 2:

```powershell
.\.venv\Scripts\python.exe -m modal deploy .\IELTS_Cambridge_16\writing\modal_task2_api.py
```

## Ollama Cloud secret

Both Task 1 and Task 2 use the Modal secret named:

```text
custom-secret
```

with the environment key:

```text
OLLAMA_API_KEY
```

The Ollama key is not required on the student's Windows computer.

## Run the app

From the project root:

```powershell
$env:IELTS_AUTH_DISABLE_GATE="1"
.\.venv\Scripts\python.exe .\IELTS_Cambridge_16\writing\run_ielts_app.py
```

## Output files

Task 1 writes its latest feedback/report files under `writing_outputs`.

Task 2 writes:

```text
writing_outputs/latest_task2_job.json
writing_outputs/latest_task2_feedback.txt
writing_outputs/latest_task2_response.json
writing_outputs/latest_task2_detailed_report.json
writing_outputs/latest_task2_detailed_report.docx
```

## GPU scale-down

Task 1 and Task 2 L4 model containers use a 2-second scale-down window and `min_containers=0`. The deployed web apps can remain live while GPU containers scale to zero between requests.
