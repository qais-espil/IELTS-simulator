# Cambridge IELTS 16 Speaking — Tkinter + Modal

This folder replaces the old tunnel/notebook backend with one deployed Modal service while preserving the Cambridge 16 Speaking tests, bundled examiner WAV files, part-specific IELTS prompts, cleaned pronunciation reporting, and local answer recordings.

## Final processing logic

1. The student completes an answer in Tkinter.
2. `answer_N.wav` is saved locally immediately.
3. The WAV is uploaded to a CPU HTTPS endpoint and stored. No ElevenLabs, Ollama, HMamba, or L4 processing starts yet.
4. This repeats for every expected question in Parts 1, 2, and 3.
5. After the final answer, Tkinter waits for all uploads, calls `/finalize`, and receives one job ID.
6. The server verifies that every expected answer exists.
7. ElevenLabs Scribe v2 transcribes all answers.
8. One L4 starts once, loads the pronunciation models once, and processes every answer sequentially.
9. When the GPU batch returns, the L4 has no more inputs and can scale down after the configured 2-second idle window.
10. CPU processing continues:
    - Ollama separates genuine pronunciation issues from ASR/alignment artefacts.
    - Fillers such as `uh`, `um`, `er`, `erm`, `ah`, `eh`, and `hmm` remain Fluency & Coherence evidence and are excluded from pronunciation-error lists.
    - The preserved Part 1, Part 2, and Part 3 content/language prompts generate per-answer feedback and proofreading.
    - A whole-test internal rubric matcher returns four criterion bands.
    - Python averages the four bands and rounds the overall result to the nearest half band.
    - KittenTTS generates `final_feedback.wav` from the final summary.
11. Tkinter downloads the result bundle and final audio, plays the audio, and creates the requested short and detailed CSV tables with local WAV paths.

The official descriptor text is used internally for matching only. It is not copied into the student-facing result.

## Files

- `modal_speaking_api.py` — complete Modal backend and HTTPS API.
- `hmamba_core.py` — the notebook's batched pronunciation/alignment runner (MMS forced alignment, ASR, stress, rhythm, and intonation analysis) adapted for one L4 batch.
- `speech_feedback_analyzer.py` — cleaned flow, rhythm, stress, intonation, and pronunciation reports.
- `speaking_prompts.py` — preserved part-specific prompts, artifact-cleaning prompt, and internal band rubric.
- `speaking_backend_utils.py` — ElevenLabs/Ollama/TTS/report helpers.
- `speaking_modal_client.py` — ordinary HTTPS client; no Modal SDK on student computers.
- `speaking_app.py` — shared Tkinter implementation for all four tests.
- `16 cam speaking test 1.py` through `4.py` — small test launchers.
- `feedback_table_templates/` — header-only examples matching the two CSV layouts you supplied.
- `feedback_2_table.csv` output columns:
  `question`, `voice record`, `transcript`, `feedback`, `proofread version`.
- `feedback_2_table_long.csv` adds:
  `grammar`, `fluency & coherence`, `lexical resource (vocabulary)`, `pronunciation`.

## 1. Modal secrets

In Modal, keep using the secret named:

```text
custom-secret
```

It must contain:

```text
OLLAMA_API_KEY=<new Ollama Cloud key>
ELEVEN_API_KEY=<new ElevenLabs key>
```

Optional endpoint protection:

```text
PRONUNCIATION_API_KEY=<your private application token>
```

When `PRONUNCIATION_API_KEY` is configured, the Tkinter client must send the same value using the local `IELTS_SPEAKING_API_KEY` setting. A shared key embedded in a widely distributed EXE can be extracted, so connect this to the existing per-student login/session service before a public production launch.

Keys previously displayed in notebooks, screenshots, or chat should be revoked and replaced.

## 2. Install local developer requirements

From this folder in PowerShell:

```powershell
python -m pip install -r .\requirements_developer.txt
```

`modal setup` is only needed on the developer computer that deploys the backend. Students do not run it.

## 3. Deploy

```powershell
python -m modal deploy .\modal_speaking_api.py
```

The first build is large because it creates the GPU image with HMamba, its supporting data, CUDA/PyTorch dependencies, forced-alignment models, and the ASR model. Normal student jobs reuse the built image rather than downloading the large data ZIP for each test.

Modal prints the actual HTTPS URL after deployment. The expected URL for this app/function name is:

```text
https://moonlit101--ielts-speaking-api-api.modal.run
```

If Modal prints a different URL, set it before launching Tkinter:

```powershell
$env:IELTS_SPEAKING_API_URL="https://YOUR-ACTUAL-URL.modal.run"
```

## 4. Run Tkinter locally

```powershell
python ".\16 cam speaking test 1.py"
```

or:

```powershell
python .\run_speaking_test.py 2
```

Students need only the client dependencies, the speaking folder/audio assets, internet access, and microphone permission. They do not need a Modal account, Modal CLI, Python SDK credentials, the owner's dashboard, or access to the model files.

## Local outputs

Each run gets its own folder under `answers`, for example:

```text
answers/
└── speaking_test_1_20260812_154500/
    ├── answer_0.wav
    ├── answer_1.wav
    ├── ...
    ├── speaking_result.json
    ├── feedback_tables_data.json
    ├── feedback.txt
    ├── feedback_2_table.csv
    ├── feedback_2_table_long.csv
    ├── feedback_2_table.html
    ├── feedback_2_table_long.html
    ├── final_feedback.wav
    └── ielts_speaking_complete_report.zip
```

If a network or server error occurs, local answer WAV files are retained and the app offers a final-submission retry.

## Important validation note

The Python files in this package were syntax-checked; API/session integration, manifest/audio mapping, artifact-cleaning safeguards, and the short/long CSV writers were tested locally. The complete cloud pipeline still needs one end-to-end deployment test in your Modal workspace because this build environment does not have your Modal account, service keys, microphone, or L4 GPU access.

## Final upload verification and Word report

The student app now opens a dedicated submission window after the last speaking answer.
It asks the Modal session which answer indexes are already present, then re-uploads every
missing WAV from the local answers folder in deterministic index order. The server is
checked again before `/finalize`; AI processing cannot start until every expected answer
is confirmed on the server.

When evaluation finishes, the client automatically creates
`IELTS_Speaking_Feedback.docx` in the local test-results folder and enables an
**Open Word report** button. The Word report contains the overall band, all four IELTS
criteria, strengths/problems/improvements, and detailed per-answer Grammar, Fluency &
Coherence, Lexical Resource, and Pronunciation sections. The local downloaded ZIP is also
updated to include this Word report.

If upgrading an existing `.venv`, install the added Word dependency with:

```powershell
.\.venv\Scripts\python.exe -m pip install "python-docx>=1.1,<2"
```
