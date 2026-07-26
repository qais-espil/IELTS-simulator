# Cambridge 16 Writing

This package contains Cambridge IELTS 16 Academic Writing Tests 1-4.

## Included

- Recreated Task 1 practice visuals with auto-fit
- Cambridge 16 Task 1 and Task 2 prompts for Tests 1-4
- Detailed Task 1 `image_description` fields sent to the LoRA evaluator
- Together mode: 60 minutes
- Separate Task 1: 20 minutes
- Separate Task 2: 40 minutes
- Persistent asynchronous Task 1 Colab workflow: `GET /health`, `POST /submit`, then `GET /result/{job_id}`
- Persistent asynchronous Task 2 Colab workflow with separate URL, job ID, feedback window, and output files

## Run On Windows PowerShell

```powershell
python run_ielts_app.py
```

The app keeps the Task 1 Colab URL and API key directly in `ielts_writing_simulator.py`:

```python
DEFAULT_WRITING_API_URL = "https://trickle-numerator-relock.ngrok-free.dev"
DEFAULT_WRITING_API_KEY = "writing123"
```

When ngrok gives you a new URL, replace only `DEFAULT_WRITING_API_URL` with the new base URL. Do not add `/submit`, `/result`, or any other path.

The Colab API script saves jobs persistently in Google Drive under:

```text
/content/drive/MyDrive/ielts_task1_jobs
```

Each job is stored in its own folder with `input.json`, `status.json`, and either `result.json` or `error.json`. If Colab restarts, queued jobs and interrupted running jobs are requeued from those files.

## Task 2 Colab API

1. Open and run the Task 2 Colab notebook.
2. Wait until it prints the available endpoints:
   - `/health`
   - `/submit`
   - `/result/{job_id}`
3. Copy only the base ngrok URL, for example `https://example.ngrok-free.dev`.
4. Paste it into `DEFAULT_TASK2_API_URL` in `ielts_writing_simulator.py`.
5. Keep `DEFAULT_TASK2_API_KEY = "writing123"`.
6. Start the local application normally:

```powershell
python run_ielts_app.py
```

The Task 2 URL constant is currently in:

```text
IELTS_Cambridge_16/writing/ielts_writing_simulator.py:43
```

Do not include `/health`, `/submit`, `/result`, or `/evaluate` in `DEFAULT_TASK2_API_URL`; paste only the base URL. A free ngrok URL may change after restarting Colab, so update the constant whenever Colab prints a new URL.

The current Task 2 notebook stores jobs under:

```text
/content/ielts_task2_jobs
```

Those jobs survive API-cell reruns in the same Colab runtime, but they disappear after a complete Colab runtime reset.

## Direct Task 1 Examples

```powershell
python Cambridge_16/Test_1/Task_1/cambridge_16_test_1_task_1.py
python Cambridge_16/Test_4/Task_1/cambridge_16_test_4_task_1.py
```

## Content Notes

The included diagrams are original schematic recreations for practice rather than copies of website images.
