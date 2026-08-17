IELTS Task 1 - Modal + server-side Ollama Cloud
===============================================

What this version changes
-------------------------
1. The desktop submits each Task 1 essay only ONCE.
2. Modal immediately returns a job ID.
3. The desktop polls /result/<job_id> every 3 seconds.
4. Stage 1 runs on the Modal L4 GPU using GPT-OSS 20B + IELTS Task 1 LoRA.
5. As soon as Stage 1 returns, the L4 method is finished and the L4 becomes
   idle. With min_containers=0 and scaledown_window=2, it can scale down almost
   immediately.
6. Stage 2 runs AFTER the L4 call finishes, inside a CPU Modal function that
   calls Ollama Cloud gpt-oss:120b.
7. The Ollama API key is read only from the Modal Secret named custom-secret.
   The Windows/Tkinter app does not need OLLAMA_AUTH or OLLAMA_API_KEY.
8. The server returns the detailed Stage 2 JSON to the desktop. The desktop then
   creates the Word report locally without making any Ollama request.

Modal Secret required
---------------------
In the Modal dashboard create/use this Secret:

    Secret name: custom-secret
    Key: OLLAMA_API_KEY
    Value: <your Ollama Cloud API key>

Do not put that key into the distributed Python files or EXE.

Deploy
------
From the project root:

    .\.venv\Scripts\python.exe -m modal deploy .\IELTS_Cambridge_16\writing\modal_api.py

The deployed endpoint should remain similar to:

    https://moonlit101--ielts-writing-task1-api-ieltsmodel-evaluate.modal.run

Always use the URL printed by Modal deploy as the source of truth.

Run locally
-----------
For local testing with the auth gate disabled:

    $env:IELTS_AUTH_DISABLE_GATE="1"
    .\.venv\Scripts\python.exe .\IELTS_Cambridge_16\writing\run_ielts_app.py

No Ollama environment variable is required on Windows.

Expected lifecycle
------------------
Desktop submits once
    -> CPU pipeline starts
    -> L4 starts and loads GPT-OSS 20B + LoRA
    -> Stage 1 evaluation finishes
    -> L4 call ends and L4 can scale down
    -> CPU pipeline calls Ollama Cloud using Modal Secret
    -> Stage 2 detailed JSON finishes
    -> desktop receives final result
    -> desktop writes JSON + DOCX report locally
