# ------------------------------------------------------------
#  IELTS Speaking Practice – one‑file prototype (updated)
# ------------------------------------------------------------

import os
import sys
import hashlib
import time
import random
import threading
import traceback
import queue
import mimetypes
import zipfile
from pathlib import Path

import numpy as np
import tkinter as tk
import sounddevice as sd
import soundfile as sf
from kittentts import KittenTTS
import requests


# ----------------------------------------------------------------------
# 0) Console safety for Windows / VS Code
# ----------------------------------------------------------------------
# Windows terminals often use cp1252, which crashes on emoji characters.
# Reconfiguring stdout/stderr and using safe_print keeps background threads
# from dying before transcription starts.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def safe_print(*args, **kwargs) -> None:
    """Print without letting console encoding errors crash the app."""
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        safe_args = [str(arg).encode("ascii", "replace").decode("ascii") for arg in args]
        print(*safe_args, **kwargs)


def load_project_env(env_path: str = ".env") -> None:
    """Load simple KEY=value pairs from a project .env file without extra deps."""
    path = Path(env_path)
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_project_env()


from pathlib import Path as _IELTSAuthPath
import sys as _ielts_auth_sys
for _ielts_auth_parent in (_IELTSAuthPath(__file__).resolve().parent, *_IELTSAuthPath(__file__).resolve().parents):
    if (_ielts_auth_parent / "auth_portal").is_dir():
        _ielts_auth_sys.path.insert(0, str(_ielts_auth_parent))
        break
from auth_portal.entrypoint_gate import guard_entrypoint as _ielts_guard_entrypoint
os.environ.setdefault("IELTS_AUTH_DISABLE_GATE", "1")
if _ielts_guard_entrypoint(entrypoint=__file__) is None:
    raise SystemExit

# ----------------------------------------------------------------------
# 1️⃣  External services (ElevenLabs, Ollama, LangChain)
# ----------------------------------------------------------------------
from elevenlabs import ElevenLabs               # ElevenLabs API (placeholder)
import ollama                                   # Ollama client (placeholder)
from langchain_core.prompts import ChatPromptTemplate
from speaking_feedback_table import save_feedback_reports
from speaking_results_window import show_speaking_results
# ----------------------------------------------------------------------
# 2) API credentials & clients
# ----------------------------------------------------------------------
# For safety, this fixed file does NOT repeat your uploaded API keys.
# Recommended Windows PowerShell setup before running:
#   setx ELEVEN_API_KEY "your_elevenlabs_key"
#   setx OLLAMA_AUTH "your_ollama_auth_token"
# Then close and reopen VS Code / Terminal.
#
# If you prefer, you can paste the values below locally on your computer.
# ElevenLabs key placeholder. Replace every ! with the real missing character before running.
# Example: if your real key has k where ! appears, change that ! to k.
ELEVEN_API_KEY = (
    os.getenv("ELEVEN_API_KEY")
    or os.getenv("eleven_labs_api_key")
    or ""
).strip()
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "https://ollama.com").strip()
OLLAMA_AUTH = os.getenv("OLLAMA_AUTH", "").strip()

ELEVEN = ElevenLabs(api_key=ELEVEN_API_KEY)
if "!" in ELEVEN_API_KEY:
    safe_print("[WARNING] ElevenLabs API key still contains ! placeholders. Replace them before running transcription.")

OLLAMA_CLIENT = ollama.Client(
    host=OLLAMA_HOST,
    headers={"Authorization": OLLAMA_AUTH} if OLLAMA_AUTH else {},
)

# ----------------------------------------------------------------------
# 3️⃣  Helper – transcription via ElevenLabs
# ----------------------------------------------------------------------
def transcribe_audio(file_path: str) -> tuple[str, float]:
    """Upload a WAV file to ElevenLabs and return the plain-text transcript."""
    safe_print("[INFO] Transcribing with ElevenLabs...")
    start = time.time()

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    if os.path.getsize(file_path) == 0:
        raise ValueError(f"Audio file is empty: {file_path}")

    with open(file_path, "rb") as f:
        result = ELEVEN.speech_to_text.convert(
            file=f, model_id="scribe_v1"
        )

    elapsed = time.time() - start
    transcript = getattr(result, "text", "") or ""
    safe_print(f"[INFO] Transcription took {elapsed:.2f}s -> {transcript}")
    return transcript, elapsed


# ----------------------------------------------------------------------
# 4️⃣  Global data (questions, UI flags, folders)
# ----------------------------------------------------------------------
PART_INTROS = {
    "Part 1": "In the first part of the exam I will ask you some personal questions.",
    "Part 2": "I'm going to give you a topic and I'd like you to talk about it for up to two minutes. Before you talk you'll have one minute to think about what you're going to say and you can make notes if you wish.",
    "Part 3": "We've been talking about a historical building that you have visited and now I'd like to ask you some questions related to this.",
}

QA_DICT = {
    "What is your job?": {"part": "Part 1", "time_range": "20-30 seconds", "intro": "First I'd like to talk to you about your job."},
    "What responsibilities do you have there?": {"part": "Part 1", "time_range": "20-30 seconds"},
    "If you had the chance, would you change this job?": {"part": "Part 1", "time_range": "20-30 seconds"},

    "What do you do in the evenings?": {"part": "Part 1", "time_range": "20-30 seconds", "intro": "Now let's move on to talk about evenings."},
    "Do you prefer to spend evenings with family or friends?": {"part": "Part 1", "time_range": "20-30 seconds"},
    "Do you ever work or study in the evenings?": {"part": "Part 1", "time_range": "20-30 seconds"},

    "Do you spend much time with your family?": {"part": "Part 1", "time_range": "20-30 seconds", "intro": "So let's now talk about family and friends."},
    "Are you still friends with people from your childhood?": {"part": "Part 1", "time_range": "20-30 seconds"},
    "Do you hope to make new friends during these times now?": {"part": "Part 1", "time_range": "20-30 seconds"},

    "Describe a historical building you have visited.": {
        "part": "Part 2",
        "time_range": "90-120 seconds",
        "cue_points": [
            "What it is",
            "Where it is",
            "What it looks like",
            "And explain why you found it interesting",
        ],
    },

    "Are there any historical buildings in your hometown?": {"part": "Part 3", "time_range": "40-60 seconds", "intro": "Now let's consider monuments and historic places."},
    "Do people in your country often visit historical buildings?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "Do children like to go to that kind of place, do you think?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "Do you think people who damage historical relics should be put in prison?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "Would people in your country agree to using government funds to preserve historical buildings?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "How often do you visit historical buildings in your city?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "Would you travel the world to visit more historical buildings?": {"part": "Part 3", "time_range": "40-60 seconds"},
}
QUESTIONS = list(QA_DICT.keys())
questions = QUESTIONS          # alias for backward‑compatibility
PART_FIRST_DISPLAYED = {"Part 1": False, "Part 2": False, "Part 3": False}
ANSWERS_FOLDER = os.path.join(os.getcwd(), "answers")
os.makedirs(ANSWERS_FOLDER, exist_ok=True)
TTS_CACHE_FOLDER = os.path.join(os.getcwd(), "tts_cache")
os.makedirs(TTS_CACHE_FOLDER, exist_ok=True)

# ----------------------------------------------------------------------
# 4.1) KittenTTS settings
# ----------------------------------------------------------------------
# Install first:
# pip install https://github.com/KittenML/KittenTTS/releases/download/0.8.1/kittentts-0.8.1-py3-none-any.whl
#
# Available v0.8 voices usually include:
# Bella, Jasper, Luna, Bruno, Rosie, Hugo, Kiki, Leo
KITTEN_MODEL_NAME = "KittenML/kitten-tts-mini-0.8"
KITTEN_VOICE = "Bella"
KITTEN_SPEED = 1.5
KITTEN_SAMPLE_RATE = 24000

_KITTEN_TTS_MODEL = None
_TTS_MODEL_LOCK = threading.Lock()
_TTS_JOBS: dict[str, threading.Thread] = {}
_TTS_JOBS_LOCK = threading.Lock()

# ----------------------------------------------------------------------
# 4.1) Colab HMamba pronunciation API settings
# ----------------------------------------------------------------------
# Keep your Google Colab notebook running first. It must print:
#   Public API URL: https://....ngrok-free.dev
# Put that URL here, or set it in Windows PowerShell before starting this app:
#   setx PRONUNCIATION_API_URL "https://your-ngrok-url.ngrok-free.dev"
#   setx PRONUNCIATION_API_KEY "hmma123"
# Then close and reopen VS Code / Terminal.
#
# The API key here must be exactly the same as API_KEY in your Colab notebook.
PRONUNCIATION_API_URL = os.getenv(
    "PRONUNCIATION_API_URL",
    os.getenv("pronunciation_api_url", ""),
).strip().rstrip("/")
PRONUNCIATION_API_KEY = (
    os.getenv("PRONUNCIATION_API_KEY")
    or os.getenv("pronunciation_api_key")
    or ""
).strip()
PRONUNCIATION_WAIT_TIMEOUT_SEC = int(os.getenv("PRONUNCIATION_WAIT_TIMEOUT_SEC", "120"))
PRONUNCIATION_ANALYZE_TIMEOUT_SEC = int(os.getenv("PRONUNCIATION_ANALYZE_TIMEOUT_SEC", "1800"))
PRONUNCIATION_REPORTS_FOLDER = os.path.join(ANSWERS_FOLDER, "pronunciation_reports")
os.makedirs(PRONUNCIATION_REPORTS_FOLDER, exist_ok=True)

# ----------------------------------------------------------------------
# 5️⃣  Few‑shot context (embedded directly in prompts)
# ----------------------------------------------------------------------
few_shot = []   # kept for compatibility; not used any more

few_shot_part1_content = """
Example Examiner Feedback (Content & Delivery – Part 1)
--------------------------------------------------------
- Brevity: Responses are short and direct, around 2–4 sentences each. ✅
- Personalization: Answers contain personal opinions and experiences. ✅
- Naturalness: Speech sounds conversational and relaxed, not memorized. ✅
- Relevance: All answers address the question directly without digression. ✅

Example:
Q: Do you prefer spending time alone or with friends?
A: I usually prefer spending time with my friends because I’m quite sociable.
We often go out for dinner or just hang out and talk. But sometimes, I do enjoy
being alone when I need to recharge. → Excellent balance of personal detail and clarity.
"""

few_shot_part1_language = """
Example Examiner Feedback (Language – Part 1)
----------------------------------------------
Fluency & Coherence:
- Speaks smoothly with natural pauses; no long hesitation. ✅
- Connects ideas well with linking words such as “because”, “so”, and “but”.

Lexical Resource:
- Vocabulary is appropriate and varied (“recharge”, “hang out”, “sociable”). ✅
- Some informal expressions are fine in Part 1.

Grammar:
- Minor tense inconsistencies (“I usually prefer” vs. “I am prefer”) noted. ⚠️
- Sentences are generally well‑structured.

Suggestions for Improvement:
- Practise expanding each idea slightly while keeping fluency.
- Review verb tense consistency for habitual vs. current activities.
"""

few_shot_part2_content = """
Example Examiner Feedback (Content – Part 2)
---------------------------------------------
- Sub‑question Coverage: All cue points addressed clearly. ✅
- Personalization: Response is fully personal and on‑topic. ✅
- Organization: Introduction, development, and conclusion are evident. ✅

Example:
Q: Describe a time when you had to make a difficult decision.
A: I once had to decide whether to move abroad for a job. It was difficult because
I had to leave my family behind. I talked to them and finally decided to go,
and it turned out to be a great experience. → Excellent structure covering all prompts.
"""

few_shot_part2_language = """
Example Examiner Feedback (Language – Part 2)
----------------------------------------------
Fluency & Coherence:
- Maintains a continuous flow for 1–2 minutes with minimal hesitation. ✅
- Uses connectors like “because”, “however”, “in the end”. ✅

Lexical Resource:
- Wide range of topic‑related vocabulary (“opportunity”, “abroad”, “challenging”). ✅
- Occasional repetition of common verbs (“decide”) – could diversify.

Grammar:
- Mostly accurate. Some slips with articles (“a job abroad” vs. “job abroad”). ⚠️
- Good use of complex sentences (“although it was hard, I decided to try”). ✅

Suggestions:
- Continue practising linking longer sentences smoothly.
- Use a few discourse markers (“to be honest”, “what’s more”) to sound natural.
"""

few_shot_part3_content = """
Example Examiner Feedback (Content – Part 3)
---------------------------------------------
- Length: Each answer expands to 2–4 sentences with reasoning. ✅
- Content type: Abstract and general, as expected for Part 3. ✅
- Comparative/Analytical: Uses comparison words like “in contrast”, “nowadays”, “compared to”. ✅
- Relevance: Answers remain on topic throughout. ✅

Example:
Q: Do you think people today have more decisions to make than in the past?
A: Yes, definitely. Nowadays people have far more choices about careers,
education, and even where to live. In the past, life was simpler but also more limited.
This freedom can be stressful because of the pressure to choose wisely. → Excellent abstract reasoning.
"""

few_shot_part3_language = """
Example Examiner Feedback (Language – Part 3)
----------------------------------------------
Fluency & Coherence:
- Expresses complex ideas with logical flow. ✅
- Occasional reformulation, but overall cohesion strong.

Lexical Resource:
- Uses advanced connectors (“in contrast”, “on the other hand”, “as a result”). ✅
- Vocabulary fits abstract topics (“pressure”, “opportunity”, “lifestyle”). ✅

Grammar:
- Complex structures handled well, minor slips in article use. ⚠️
- Consistent tense control in comparisons between past and present.

Suggestions:
- Practise adding short examples to support abstract statements.
- Review conditional and comparative structures to strengthen argumentation.
"""

# ----------------------------------------------------------------------
# 6️⃣  Prompt templates (few‑shot inserted)
# ----------------------------------------------------------------------
part1_content_prompt = ChatPromptTemplate.from_template(
    (
        "You are an IELTS examiner. Review the **full Part 1 transcript** below:\n\n"
        "Check and comment on:\n"
        "1. Brevity (2–4 sentences per answer)\n"
        "2. Personalization (is it personal or general)\n"
        "3. Naturalness (conversational)\n"
        "4. Relevance (answers the question directly)\n\n"
        f"{few_shot_part1_content}\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

part1_language_prompt = ChatPromptTemplate.from_template(
    (
        "You are an IELTS examiner. Review the **full Part 1 transcript** below.\n\n"
        "Provide examiner‑style feedback on:\n"
        "1. Fluency & Coherence\n"
        "2. Lexical Resource\n"
        "3. Grammar\n"
        "4. Suggestions for Improvement\n\n"
        f"{few_shot_part1_language}\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

part2_content_prompt = ChatPromptTemplate.from_template(
    (
        "You are an IELTS examiner. Review the **full Part 2 transcript** below:\n\n"
        f"{few_shot_part2_content}\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

part2_language_prompt = ChatPromptTemplate.from_template(
    (
        "You are an IELTS examiner. Review the **full Part 2 transcript** below.\n\n"
        f"{few_shot_part2_language}\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

part3_content_prompt = ChatPromptTemplate.from_template(
    (
        "You are an IELTS examiner. Review the **full Part 3 transcript** below:\n\n"
        f"{few_shot_part3_content}\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

part3_language_prompt = ChatPromptTemplate.from_template(
    (
        "You are an IELTS examiner. Review the **full Part 3 transcript** below.\n\n"
        f"{few_shot_part3_language}\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

proofread_answer_prompt = ChatPromptTemplate.from_template(
    (
        "Proofread the IELTS speaking answer below. Keep the candidate's original "
        "meaning and first-person voice. Fix grammar, word choice, punctuation, "
        "and sentence flow. Return only the corrected answer, with no labels or notes.\n\n"
        "Candidate Transcript:\n"
        "{candidate_transcript}\n"
    )
)

# ----------------------------------------------------------------------
# 7️⃣  LLM wrapper (adds a tiny system prompt)
# ----------------------------------------------------------------------
def get_feedback(prompt_template: ChatPromptTemplate, transcript: str) -> str:
    """Send a transcript to Ollama – the prompt already contains the few‑shot examples."""
    messages = [
        {"role": "system", "content": "You are an IELTS examiner. Provide feedback exactly as instructed."},
        {"role": "user",   "content": prompt_template.format(candidate_transcript=transcript)},
    ]
    try:
        resp = OLLAMA_CLIENT.chat(model="gpt-oss:120b-cloud", messages=messages, stream=False)
        return resp["message"]["content"]
    except Exception as exc:  # pragma: no cover
        return f"[Error contacting Ollama]: {exc}"


def proofread_answer(transcript: str) -> str:
    """Return a corrected version of one transcribed answer."""
    if not transcript.strip():
        return ""
    proofread = get_feedback(proofread_answer_prompt, transcript).strip()
    if proofread.startswith("[Error"):
        return ""
    return proofread

# ----------------------------------------------------------------------
# 8️⃣  TTS, timers & audio recording (silence‑detection)
# ----------------------------------------------------------------------
recording = False
fs = 44100
recorded_chunks: list[np.ndarray] = []
stream = None
timer_after_id = None
silence_threshold = 0.001  # RMS below this is considered quiet
silence_duration = 5.0    # seconds of continuous quiet → auto‑skip
silence_start_time = None
current_wav_path = None
current_answer_index = None
current_question_token = 0
app_closing = False
final_summary_started = False
processing_lock = threading.Lock()
processing_started: set[int] = set()
processing_threads: list[threading.Thread] = []
# Only send one pronunciation request to Colab at a time.
# This prevents multiple answer-processing threads from overloading the single Colab server.
pronunciation_api_lock = threading.Lock()
answers_lock = threading.Lock()
ui_queue: queue.Queue = queue.Queue()
animation_after_id = None
pulse_step = 0
pulse_direction = 1


def call_on_main(func, *args, **kwargs):
    """Run *func* on Tkinter's main thread."""
    if threading.current_thread() is threading.main_thread():
        return func(*args, **kwargs)
    ui_queue.put((func, args, kwargs))
    return None


def poll_ui_queue():
    """Process queued UI work safely from the Tkinter thread."""
    if app_closing:
        return
    try:
        while True:
            func, args, kwargs = ui_queue.get_nowait()
            try:
                func(*args, **kwargs)
            except tk.TclError:
                pass
            except Exception:
                safe_print("[ERROR] UI callback failed:")
                safe_print(traceback.format_exc())
    except queue.Empty:
        pass

    try:
        if root.winfo_exists():
            root.after(50, poll_ui_queue)
    except (NameError, tk.TclError):
        pass


def widget_exists(widget) -> bool:
    try:
        return widget is not None and widget.winfo_exists()
    except (NameError, tk.TclError):
        return False


def safe_widget_config(widget, **kwargs) -> None:
    if widget_exists(widget):
        try:
            widget.config(**kwargs)
        except tk.TclError:
            pass


def cancel_timer() -> None:
    global timer_after_id
    if timer_after_id:
        try:
            root.after_cancel(timer_after_id)
        except (NameError, tk.TclError):
            pass
        timer_after_id = None


def _get_kitten_model():
    """Load KittenTTS once and reuse it for every examiner line."""
    global _KITTEN_TTS_MODEL
    with _TTS_MODEL_LOCK:
        if _KITTEN_TTS_MODEL is None:
            print(f"[TTS] Loading KittenTTS model: {KITTEN_MODEL_NAME}")
            _KITTEN_TTS_MODEL = KittenTTS(KITTEN_MODEL_NAME)
    return _KITTEN_TTS_MODEL


def _tts_cache_path(text: str) -> str:
    """Return a stable WAV filename for this text + voice + speed."""
    cache_key = f"{KITTEN_MODEL_NAME}|{KITTEN_VOICE}|{KITTEN_SPEED}|{text}"
    digest = hashlib.sha256(cache_key.encode("utf-8")).hexdigest()[:24]
    return os.path.join(TTS_CACHE_FOLDER, f"tts_{digest}.wav")


def _generate_tts_file(text: str) -> str:
    """Generate KittenTTS audio to a WAV file if it is not already cached."""
    wav_path = _tts_cache_path(text)
    if os.path.exists(wav_path):
        return wav_path

    model = _get_kitten_model()

    # Keep generation locked because local TTS models are often not thread-safe.
    with _TTS_MODEL_LOCK:
        if os.path.exists(wav_path):
            return wav_path

        print(f"[TTS] Generating audio cache: {text[:70]}...")
        audio = model.generate(text, voice=KITTEN_VOICE, speed=KITTEN_SPEED)

        tmp_path = wav_path + ".tmp.wav"
        sf.write(tmp_path, audio, KITTEN_SAMPLE_RATE)
        os.replace(tmp_path, wav_path)

    return wav_path


def predownload_tts(text: str) -> None:
    """Start generating one TTS line in the background."""
    if not text or not text.strip():
        return

    wav_path = _tts_cache_path(text)
    if os.path.exists(wav_path):
        return

    with _TTS_JOBS_LOCK:
        existing = _TTS_JOBS.get(wav_path)
        if existing and existing.is_alive():
            return

        def worker():
            try:
                _generate_tts_file(text)
            except Exception as exc:
                print(f"[TTS] Background generation failed: {exc}")

        job = threading.Thread(target=worker, daemon=True)
        _TTS_JOBS[wav_path] = job
        job.start()


def predownload_upcoming_audio(start_index: int, count: int = 4) -> None:
    """Pre-generate upcoming part intros and questions while the user is answering."""
    for idx in range(start_index, min(start_index + count, len(questions))):
        q = questions[idx]
        part = QA_DICT[q]["part"]
        if not PART_FIRST_DISPLAYED.get(part, False):
            predownload_tts(PART_INTROS[part])
        predownload_tts(q)

    predownload_tts("Now we finish the IELTS test.")
    predownload_tts("The speaking practice is finished. Your answer recordings have been saved.")


def speak(text: str) -> float:
    """Speak text by generating the KittenTTS WAV first, then playing cached audio."""
    if not text or not text.strip():
        return 0.0

    start = time.time()
    wav_path = _generate_tts_file(text)
    audio, sample_rate = sf.read(wav_path, dtype="float32")
    sd.play(audio, sample_rate)
    sd.wait()
    return time.time() - start


def start_recording(filename: str, answer_index: int | None = None) -> None:
    """Begin recording audio (silence detection enabled)."""
    global recording, recorded_chunks, stream, current_wav_path, current_answer_index, silence_start_time

    if app_closing:
        return

    recording = True
    recorded_chunks = []
    current_wav_path = filename
    current_answer_index = answer_index
    silence_start_time = None

    stream = sd.InputStream(samplerate=fs, channels=1, callback=audio_callback)
    stream.start()


def stop_recording(_unused: str | None = None) -> bool:
    """Stop the stream, write the wav file, and cancel any active timer."""
    global recording, stream, recorded_chunks, current_wav_path

    if not recording:
        cancel_timer()
        return False

    recording = False

    try:
        if stream:
            stream.stop()
            stream.close()
    finally:
        globals()["stream"] = None

    if recorded_chunks and current_wav_path:
        data = np.concatenate(recorded_chunks, axis=0)
        sf.write(current_wav_path, data, fs)
        safe_print(f"[INFO] Saved recording -> {current_wav_path}")
    else:
        safe_print("[WARN] No audio chunks were recorded.")

    cancel_timer()
    return True


def audio_callback(indata, frames, time_info, status) -> None:
    """Collect audio chunks and watch for a 5-second silence block."""
    global recorded_chunks, recording, silence_start_time

    if not recording:
        return

    recorded_chunks.append(indata.copy())

    if status:
        safe_print(f"[WARN] Audio callback status: {status}")

    # ---- silence detection -----------------------------------------
    rms = np.sqrt(np.mean(indata**2))
    if rms > silence_threshold:
        silence_start_time = None
        return

    # quiet chunk
    if silence_start_time is None:
        silence_start_time = time.time()
    elif time.time() - silence_start_time >= silence_duration:
        # 5 seconds of silence -> stop this answer and move on.
        # Queue this for the Tkinter thread; do not touch Tkinter directly
        # from the sounddevice callback thread.
        call_on_main(finish_current_answer_and_continue)
        silence_start_time = None


def countdown(seconds: int, mode: str = "Time", callback=None) -> None:
    """Display a simple second-by-second counter in the GUI."""

    def start_countdown():
        global timer_after_id
        cancel_timer()

        def tick(remaining: int):
            global timer_after_id
            if app_closing:
                return
            if remaining >= 0:
                safe_widget_config(timer_label, text=f"{mode}: {remaining} s")
                try:
                    timer_after_id = root.after(1000, lambda: tick(remaining - 1))
                except tk.TclError:
                    timer_after_id = None
            else:
                timer_after_id = None
                if callback:
                    callback()

        tick(seconds)

    call_on_main(start_countdown)


def animate_circle():
    """Small non-blocking pulsing animation for the recording circle."""
    global animation_after_id, pulse_step, pulse_direction

    if app_closing:
        return

    try:
        if recording and widget_exists(canvas):
            # Keep the circle bounded instead of repeatedly scaling forever.
            radius = 50 + (pulse_step * 1.5)
            canvas.coords(circle, 100 - radius, 100 - radius, 100 + radius, 100 + radius)
            pulse_step += pulse_direction
            if pulse_step >= 8:
                pulse_direction = -1
            elif pulse_step <= 0:
                pulse_direction = 1
        animation_after_id = root.after(80, animate_circle)
    except tk.TclError:
        animation_after_id = None


# ----------------------------------------------------------------------
# 9️⃣  Notebook helper (for Part 2)
# ----------------------------------------------------------------------
def open_notebook_app():
    nb = tk.Toplevel()
    nb.title("Notebook")
    nb.geometry("600x400")
    nb.configure(bg="#1e1e2f")
    txt = tk.Text(nb, wrap="word", font=("Arial", 12), bg="#f3f3f3")
    txt.pack(expand=True, fill="both")


# ----------------------------------------------------------------------
# 🔟  Part 2 cue‑card handling (1‑minute prep + notebook)
# ----------------------------------------------------------------------
open_button = None  # will hold the “Open Notebook” button instance


def show_part2_cue(question: str) -> None:
    """Display the cue‑card + “Open Notebook” button for Part 2."""
    global open_button
    cue_text = "\n".join(f"- {pt}" for pt in QA_DICT[question].get("cue_points", []))
    safe_widget_config(
        label,
        text=f"Part 2 Cue Card:\n\n{question}\n\nCue points:\n{cue_text}"
    )
    if open_button:
        open_button.destroy()
    open_button = tk.Button(
        root,
        text="Open Notebook (1 min prep)",
        font=("Arial", 12),
        command=open_notebook_app,
    )
    open_button.pack(pady=5)


def start_part2_speaking(question: str, answer_index: int, token: int | None = None):
    """Begin the speaking phase for a Part 2 question."""
    global open_button

    if token is not None and token != current_question_token:
        return

    if open_button and open_button.winfo_exists():
        open_button.destroy()

    # pick a random duration inside the allowed range
    min_sec, max_sec = map(
        int,
        [s.strip().split()[0] for s in QA_DICT[question]["time_range"].split("-")]
    )
    duration = random.randint(min_sec, max_sec)

    safe_widget_config(label, text=f"Now speak on this topic for {duration} seconds:\n\n{question}")
    speak(f"Now speak on this topic for {duration} seconds.")
    predownload_upcoming_audio(answer_index + 1, count=4)

    wav_path = os.path.join(ANSWERS_FOLDER, f"answer_{answer_index}.wav")
    start_recording(wav_path, answer_index)

    # When the speaking timer ends, stop recording, process the answer, go on.
    countdown(
        duration,
        mode="Speaking",
        callback=lambda: (
            finish_current_answer_and_continue(),
        ),
    )


def schedule_part2_preparation(question: str, answer_index: int, token: int | None = None):
    """
    Called when a Part 2 question first appears.
    1 minute preparation -> then call ``start_part2_speaking``.
    """
    show_part2_cue(question)
    countdown(60, mode="Preparation", callback=lambda: start_part2_speaking(question, answer_index, token))


# ----------------------------------------------------------------------
# 1️⃣0.5️⃣  Colab pronunciation report helper
# ----------------------------------------------------------------------
def _pronunciation_api_headers() -> dict[str, str]:
    """Headers used for both /health and /analyze."""
    headers = {"ngrok-skip-browser-warning": "true"}
    if PRONUNCIATION_API_KEY:
        headers["x-api-key"] = PRONUNCIATION_API_KEY
    return headers


def _is_ngrok_not_found_response(response: requests.Response) -> bool:
    """Return True when ngrok itself answered, not the Colab app."""
    body = response.text[:1000].lower()
    return response.status_code == 404 and (
        "assets.ngrok.com" in body
        or "<html" in body and "ngrok" in body
    )


def wait_for_pronunciation_api(timeout_seconds: int = PRONUNCIATION_WAIT_TIMEOUT_SEC) -> dict:
    """Check that the Colab HMamba API is alive before uploading audio."""
    if not PRONUNCIATION_API_URL:
        raise RuntimeError(
            "PRONUNCIATION_API_URL is empty. Start the Colab HMamba notebook, copy its current Public API URL, "
            "then set PRONUNCIATION_API_URL before running this app."
        )

    start = time.time()
    last_error = None
    headers = _pronunciation_api_headers()

    while time.time() - start < timeout_seconds:
        try:
            response = requests.get(
                f"{PRONUNCIATION_API_URL}/health",
                headers=headers,
                timeout=10,
            )
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "ready":
                    return data
                last_error = f"unexpected health payload: {data}"
            elif _is_ngrok_not_found_response(response):
                raise RuntimeError(
                    "ngrok returned 404 for /health. The configured PRONUNCIATION_API_URL is stale or points "
                    "to the wrong tunnel. Copy the current Public API URL from the running Colab notebook."
                )
            else:
                last_error = f"HTTP {response.status_code}: {response.text[:300]}"
        except Exception as exc:
            if "ngrok returned 404" in str(exc):
                raise
            last_error = str(exc)

        safe_print("[HMAMBA] Waiting for Colab API...", last_error)
        time.sleep(5)

    raise TimeoutError(f"Colab API was not ready after {timeout_seconds}s. Last error: {last_error}")


def request_pronunciation_report(wav_path: str, transcript: str, answer_index: int) -> dict:
    """
    Send one recorded answer + its ElevenLabs transcript to the Colab HMamba API.

    Returns metadata with timing and output paths. It does not raise to the main
    app; errors are captured in the returned dict so IELTS feedback can continue.
    """
    report_meta = {
        "ok": False,
        "enabled": bool(PRONUNCIATION_API_URL),
        "answer_index": answer_index,
        "api_url": PRONUNCIATION_API_URL,
        "zip_path": None,
        "extract_dir": None,
        "response_seconds": None,
        "error": None,
    }

    if not PRONUNCIATION_API_URL:
        report_meta["error"] = "PRONUNCIATION_API_URL is empty; skipped pronunciation report."
        return report_meta
    if not PRONUNCIATION_API_KEY:
        report_meta["error"] = "PRONUNCIATION_API_KEY is empty; skipped pronunciation report."
        return report_meta
    if not transcript.strip():
        report_meta["error"] = "Transcript is empty; skipped pronunciation report."
        return report_meta
    if not os.path.exists(wav_path):
        report_meta["error"] = f"Audio file not found: {wav_path}"
        return report_meta

    output_zip = Path(PRONUNCIATION_REPORTS_FOLDER) / f"answer_{answer_index:02d}_hmamba_reports.zip"
    extract_dir = Path(PRONUNCIATION_REPORTS_FOLDER) / f"answer_{answer_index:02d}"
    extract_dir.mkdir(parents=True, exist_ok=True)

    mime_type = mimetypes.guess_type(wav_path)[0] or "application/octet-stream"
    headers = _pronunciation_api_headers()

    # Do not send multiple requests to the single Colab server at the same time.
    with pronunciation_api_lock:
        start = time.time()
        try:
            health = wait_for_pronunciation_api()
            safe_print(f"[HMAMBA] Colab API ready for answer {answer_index}: {health}")

            with open(wav_path, "rb") as audio_file:
                files = {
                    "audio": (os.path.basename(wav_path), audio_file, mime_type),
                }
                data = {
                    "transcript": transcript,
                }
                safe_print(f"[HMAMBA] Sending answer {answer_index} to Colab...")
                response = requests.post(
                    f"{PRONUNCIATION_API_URL}/analyze",
                    headers=headers,
                    files=files,
                    data=data,
                    timeout=PRONUNCIATION_ANALYZE_TIMEOUT_SEC,
                )

            if response.status_code != 200:
                raise RuntimeError(f"HTTP {response.status_code}: {response.text[:1000]}")

            output_zip.write_bytes(response.content)
            with zipfile.ZipFile(output_zip, "r") as z:
                z.extractall(extract_dir)

            elapsed = time.time() - start
            report_meta.update(
                {
                    "ok": True,
                    "zip_path": str(output_zip),
                    "extract_dir": str(extract_dir),
                    "response_seconds": round(elapsed, 2),
                    "error": None,
                }
            )
            safe_print(
                f"[HMAMBA] Answer {answer_index} reports downloaded in {elapsed:.2f}s -> {extract_dir}"
            )
        except Exception as exc:
            elapsed = time.time() - start
            report_meta["response_seconds"] = round(elapsed, 2)
            report_meta["error"] = str(exc)
            safe_print(f"[HMAMBA][ERROR] Answer {answer_index} pronunciation report failed: {exc}")
            safe_print(traceback.format_exc())

    return report_meta


# ----------------------------------------------------------------------
# 1️⃣1️⃣  Core pipeline – transcription → LLM → store result
# ----------------------------------------------------------------------
answers_log = []  # list of dicts with all info about each answer


def clean_for_tts(raw: str) -> str:
    """Strip characters that confuse TTS playback and normalise whitespace."""
    # Remove common emoji/symbols that TTS engines and Windows consoles may mishandle.
    for ch in "✅❌⚠️🔍🎤🕒➡→←↑↓─–—•[]{}<>":
        raw = raw.replace(ch, " ")
    # collapse multiple spaces / line-breaks into a single space
    return " ".join(raw.split())


def launch_feedback_for_current_answer():
    """Spawn exactly one background thread for the current recorded answer."""
    global current_wav_path, current_answer_index

    wav_path = current_wav_path
    answer_index = current_answer_index

    # Clear immediately so Skip, timer expiry, and silence detection cannot
    # process the same answer twice.
    current_wav_path = None
    current_answer_index = None

    if wav_path is None or answer_index is None:
        return

    with processing_lock:
        if answer_index in processing_started:
            return
        processing_started.add(answer_index)

    t = threading.Thread(
        target=process_answer,
        args=(wav_path, answer_index),
        daemon=True,
    )
    processing_threads.append(t)
    t.start()


def process_answer(wav_path: str, answer_index: int) -> None:
    """
    Transcribe with ElevenLabs, send audio+transcript to Colab HMamba,
    request LLM feedback, then store everything in ``answers_log``.
    """
    if answer_index < 0 or answer_index >= len(questions):
        safe_print(f"[ERROR] Invalid answer index: {answer_index}")
        return

    question = questions[answer_index]
    part = QA_DICT[question]["part"]
    transcription_seconds = None
    pronunciation_report = {
        "ok": False,
        "enabled": bool(PRONUNCIATION_API_URL),
        "answer_index": answer_index,
        "api_url": PRONUNCIATION_API_URL,
        "zip_path": None,
        "extract_dir": None,
        "response_seconds": None,
        "error": "Skipped because transcription did not complete yet.",
    }

    try:
        transcript, transcription_seconds = transcribe_audio(wav_path)
    except Exception as exc:
        transcript = ""
        content_fb = (
            "[Transcription failed] The answer could not be transcribed. "
            f"Reason: {exc}"
        )
        language_fb = "[No language feedback generated because transcription failed.]"
        pronunciation_report["error"] = "Skipped because transcription failed."
        safe_print("[ERROR] Transcription failed:")
        safe_print(traceback.format_exc())
    else:
        # NEW: after ElevenLabs returns the transcript, send the same audio+transcript
        # to the Colab HMamba API and download the pronunciation CSV/JSON reports.
        pronunciation_report = request_pronunciation_report(
            wav_path=wav_path,
            transcript=transcript,
            answer_index=answer_index,
        )

        # ---- pick the right prompts ------------------------------------
        if part == "Part 1":
            content_fb = get_feedback(part1_content_prompt, transcript)
            language_fb = get_feedback(part1_language_prompt, transcript)
        elif part == "Part 2":
            content_fb = get_feedback(part2_content_prompt, transcript)
            language_fb = get_feedback(part2_language_prompt, transcript)
        elif part == "Part 3":
            content_fb = get_feedback(part3_content_prompt, transcript)
            language_fb = get_feedback(part3_language_prompt, transcript)
        else:
            content_fb = language_fb = "No feedback (unknown part)."

    proofread_text = proofread_answer(transcript)

    entry = {
        "index": answer_index,
        "question": question,
        "part": part,
        "wav_path": wav_path,
        "transcript": transcript,
        "proofread_text": proofread_text,
        "transcription_seconds": transcription_seconds,
        "pronunciation_report": pronunciation_report,
        "feedback_raw": f"{content_fb}\n\n{language_fb}",
        "feedback_clean": clean_for_tts(f"{content_fb}\n\n{language_fb}"),
    }

    with answers_lock:
        # Replace any existing entry with the same index, then keep order stable.
        answers_log[:] = [e for e in answers_log if e["index"] != answer_index]
        answers_log.append(entry)
        answers_log.sort(key=lambda e: e["index"])

    if pronunciation_report.get("ok"):
        safe_print(
            f"[INFO] Finished answer {answer_index} ({part}). "
            f"Pronunciation reports: {pronunciation_report.get('extract_dir')}"
        )
    else:
        safe_print(
            f"[INFO] Finished answer {answer_index} ({part}). "
            f"Pronunciation report not available: {pronunciation_report.get('error')}"
        )


def finish_current_answer_and_continue():
    """Stop the current recording, launch feedback once, and go to next question."""
    if app_closing:
        return

    # Prevent duplicate timer/silence/skip callbacks from advancing more than once.
    if not recording and current_wav_path is None:
        return

    stop_recording()
    launch_feedback_for_current_answer()
    next_question()


# ----------------------------------------------------------------------
# 1️⃣2️⃣  Navigation helpers (question → next)
# ----------------------------------------------------------------------
i = 0  # current question index (global)


def next_question():
    """Advance to the next question, set up TTS/recording or the Part 2 flow."""
    global i, current_question_token, final_summary_started

    if app_closing:
        return

    if i >= len(questions):
        if final_summary_started:
            return
        final_summary_started = True
        safe_widget_config(label, text="Processing final feedback and saving your report...")
        safe_widget_config(timer_label, text="")
        threading.Thread(target=finalize_test, daemon=True).start()
        return

    answer_index = i
    q = questions[answer_index]
    part = QA_DICT[q]["part"]
    current_question_token += 1
    token = current_question_token
    i += 1
    predownload_upcoming_audio(answer_index, count=4)

    # ----- show part intro once ----------------------------------------------
    if not PART_FIRST_DISPLAYED[part]:
        intro_dur = speak(PART_INTROS[part])
        safe_print(f"[TTS] {part} intro took {intro_dur:.2f}s")
        PART_FIRST_DISPLAYED[part] = True

    # ----- compute max speaking time -----------------------------------------
    tr = QA_DICT[q]["time_range"]
    max_seconds = int(tr.split("-")[-1].split()[0]) if "-" in tr else int(tr.split()[0])

    safe_widget_config(label, text=f"{part}: {q}")

    # ----- Part 2 has a special workflow -------------------------------------
    if part == "Part 2":
        schedule_part2_preparation(q, answer_index, token)
        return

    # ----- Normal parts (1 & 3) ----------------------------------------------
    def tts_and_record(question: str, idx: int, allowed_seconds: int, my_token: int):
        tts_dur = speak(question)
        safe_print(f"[TTS] Question took {tts_dur:.2f}s")
        predownload_upcoming_audio(idx + 1, count=4)

        def begin_recording():
            if app_closing or my_token != current_question_token:
                return
            wav_file = os.path.join(ANSWERS_FOLDER, f"answer_{idx}.wav")
            start_recording(wav_file, idx)
            countdown(
                allowed_seconds,
                mode="Speaking",
                callback=finish_current_answer_and_continue,
            )

        call_on_main(begin_recording)

    threading.Thread(
        target=tts_and_record,
        args=(q, answer_index, max_seconds, token),
        daemon=True,
    ).start()


def proceed_to_next():
    """Skip / Next button handler."""
    global current_question_token

    if app_closing:
        return

    # Invalidate any background TTS/prep callback for the current question.
    current_question_token += 1

    if recording:
        finish_current_answer_and_continue()
    else:
        cancel_timer()
        next_question()


# ----------------------------------------------------------------------
# 1️⃣3️⃣  FINAL‑SUMMARY PROMPT & helper (full, not truncated)
# ----------------------------------------------------------------------
FINAL_SUMMARY_PROMPT = """
You are an IELTS examiner. Using the **already‑generated part‑wise feedback**
(for Parts 1, 2 and 3) write a concise overall report that ONLY covers the
three IELTS skill areas:

1️⃣ Fluency & Coherence  
2️⃣ Lexical Resource  
3️⃣ Grammar  

Structure the report with the headings **Strengths**, **Weaknesses**, and
**Actionable suggestions**.

Guidelines:

* Do NOT repeat the concrete error‑correction tables – they have already been
  shown in the part‑wise feedback.
* If you need to illustrate a weakness, you may **quote a short fragment**
  (one‑ or two‑sentence piece) from the candidate’s answer, e.g.
  *“*I rather have a small family…*”.  
  **Do not** label the fragment with a number (“Answer 1”, “the first
  response”, …) and **do not** give the full corrected sentence.
* When you mention a grammar or lexical weakness, give a **brief correct‑format hint**
  (e.g. “use *I would rather …* instead of *I rather …*”).
* Keep the tone professional, supportive and short (≈ 150‑200 words).

Below are the six part‑wise feedback blocks (content + language for each
part). Use them only as background information; do not copy their wording.

--- Part 1 Content Feedback ---
{part1_content}

--- Part 1 Language Feedback ---
{part1_language}

--- Part 2 Content Feedback ---
{part2_content}

--- Part 2 Language Feedback ---
{part2_language}

--- Part 3 Content Feedback ---
{part3_content}

--- Part 3 Language Feedback ---
{part3_language}
"""
final_summary_prompt = ChatPromptTemplate.from_template(FINAL_SUMMARY_PROMPT)  # ← NEW


def _collect_partwise_feedback() -> dict[str, str]:
    """Gather the six strings that the final-summary prompt expects."""
    parts = {
        "part1_content": "",
        "part1_language": "",
        "part2_content": "",
        "part2_language": "",
        "part3_content": "",
        "part3_language": "",
    }

    with answers_lock:
        entries = list(sorted(answers_log, key=lambda e: e["index"]))

    for entry in entries:
        # split once - feedback is stored as "<content>\n\n<language>"
        if "\n\n" in entry["feedback_raw"]:
            content_fb, language_fb = entry["feedback_raw"].split("\n\n", 1)
        else:
            content_fb, language_fb = entry["feedback_raw"], ""
        key_base = f"part{entry['part'][-1]}"          # "part1", "part2", "part3"
        parts[f"{key_base}_content"]  += content_fb.strip() + "\n\n"
        parts[f"{key_base}_language"] += language_fb.strip() + "\n\n"

    for k in parts:
        parts[k] = parts[k].strip()   # remove trailing new-lines
    return parts


def generate_dynamic_final_feedback() -> str:
    """Call Ollama with the full FINAL_SUMMARY_PROMPT and return the report."""
    fb = _collect_partwise_feedback()

    messages = [
        {"role": "system", "content": "You are an IELTS examiner. Produce a concise overall report."},
        {"role": "user",   "content": final_summary_prompt.format(**fb)},
    ]

    try:
        resp = OLLAMA_CLIENT.chat(
            model="gpt-oss:120b-cloud",   # replace with your preferred model
            messages=messages,
            stream=False,
        )
        return resp["message"]["content"]
    except Exception as exc:               # pragma: no cover
        return f"[Error generating final feedback]: {exc}"


def finalize_test():
    """Wait for answer-processing threads, create final summary, then show results."""
    try:
        speak("Now we finish the IELTS test.")

        # Wait for transcription/feedback threads that are already running.
        # This prevents the final report from being generated before transcripts exist.
        for t in list(processing_threads):
            if t.is_alive():
                # Pronunciation analysis may take several minutes because it waits
                # for Colab to generate and return the ZIP reports.
                t.join(timeout=PRONUNCIATION_ANALYZE_TIMEOUT_SEC + 300)

        generate_final_summary()
    except Exception:
        safe_print("[ERROR] Could not finalize speaking test:")
        safe_print(traceback.format_exc())
        call_on_main(close_app)


# ----------------------------------------------------------------------
# 1️⃣4️⃣  Final summary (local TTS, cleaned for speech)
# ----------------------------------------------------------------------
# static fallback – will be used only if the LLM request fails
final_feedback = """ Section 1. Fluency and cohesion. You are clear and easy to follow. ... """  # truncated


def _save_all_feedback_to_txt(final_report: str) -> dict:
    """
    Write every piece of feedback that has been collected so far
    (per‑answer + the final overall report) to a single
    ``feedback.txt`` file inside the ``answers`` folder.

    The file layout:

    ────────────────────────────────────────
    ANSWER 0 – Part 1
    Question: <question text>
    Transcript: <transcribed answer>
    Feedback:
    <content + language feedback>

    (repeated for each answer)

    ────────────────────────────────────────
    FINAL OVERALL REPORT
    <final_report>
    ────────────────────────────────────────
    """
    reports = save_feedback_reports(ANSWERS_FOLDER, answers_log, final_report)
    safe_print(f"[OK] Feedback saved to -> {reports['feedback_txt']}")
    safe_print(f"[OK] Feedback table CSV -> {reports['feedback_csv']}")
    safe_print(f"[OK] Feedback table HTML -> {reports['feedback_html']}")
    return reports


def generate_final_summary():
    """
    After the last question, fetch the AI‑generated overall report,
    clean it for TTS playback, and read it aloud.  If the LLM call fails,
    fall back to the static placeholder.
    """
    dynamic_report = generate_dynamic_final_feedback()
    report_raw = dynamic_report if not dynamic_report.startswith("[Error") else final_feedback

    # ---- make the text TTS‑friendly -----------------------------------------
    report_for_tts = clean_for_tts(report_raw)

    speak("Here is the overall feedback summary.")
    speak(report_for_tts)

    # --------------------------------------------------------------
    #  Persist everything and show the Tkinter result table.
    # --------------------------------------------------------------
    reports = _save_all_feedback_to_txt(report_raw)
    with answers_lock:
        result_entries = list(sorted(answers_log, key=lambda e: e["index"]))
    call_on_main(show_speaking_results, root, result_entries, reports, on_close=close_app)




def close_app():
    """Cleanly close audio, timers, animation, and the Tk window."""
    global app_closing, animation_after_id
    app_closing = True
    try:
        if recording:
            stop_recording()
    except Exception:
        pass
    cancel_timer()
    if animation_after_id:
        try:
            root.after_cancel(animation_after_id)
        except (NameError, tk.TclError):
            pass
        animation_after_id = None
    try:
        if root.winfo_exists():
            root.destroy()
    except (NameError, tk.TclError):
        pass


# ----------------------------------------------------------------------
# 1️⃣5️⃣  GUI construction (consistent colours, no stray spaces)
# ----------------------------------------------------------------------

root = tk.Tk()
root.title("IELTS Speaking Practice")
root.geometry("620x700")
root.configure(bg="#1e1e2f")

label = tk.Label(
    root,
    text="",
    wraplength=560,
    font=("Arial", 14),
    justify="left",
    fg="white",
    bg="#1e1e2f",
)
label.pack(pady=10)

timer_label = tk.Label(
    root,
    text="",
    font=("Arial", 14, "bold"),
    fg="cyan",
    bg="#1e1e2f",
)
timer_label.pack(pady=5)

canvas = tk.Canvas(root, width=200, height=200, bg="#1e1e2f", highlightthickness=0)
canvas.pack(pady=20)
circle = canvas.create_oval(50, 50, 150, 150, fill="#4e5cff", outline="")

next_button = tk.Button(
    root,
    text="Skip / Next Question",
    font=("Helvetica", 14),
    bg="#4e5cff",
    fg="white",
    activebackground="#6870ff",
    command=proceed_to_next,
)
next_button.pack(pady=20)

# ----------------------------------------------------------------------
# 1️⃣6️⃣  Launch the app
# ----------------------------------------------------------------------
root.protocol("WM_DELETE_WINDOW", close_app)
poll_ui_queue()
animate_circle()
root.after(100, next_question)
root.mainloop()


# ----------------------------------------------------------------------
# 1️⃣7️⃣  Utility: pretty‑print all prompt objects (optional)
# ----------------------------------------------------------------------
def print_full_feedback():
    safe_print("\n===== Part 1 Content Prompt =====\n", part1_content_prompt)
    safe_print("\n===== Part 1 Language Prompt =====\n", part1_language_prompt)
    safe_print("\n===== Part 2 Content Prompt =====\n", part2_content_prompt)
    safe_print("\n===== Part 2 Language Prompt =====\n", part2_language_prompt)
    safe_print("\n===== Part 3 Content Prompt =====\n", part3_content_prompt)
    safe_print("\n===== Part 3 Language Prompt =====\n", part3_language_prompt)
    safe_print("\n===== FINAL SUMMARY PROMPT (full) =====\n", FINAL_SUMMARY_PROMPT)

# Uncomment the next line if you want the prompts printed on start‑up:
# print_full_feedback()
