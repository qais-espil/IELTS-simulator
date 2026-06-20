# ------------------------------------------------------------
#  IELTS Speaking Practice – one‑file prototype (updated)
# ------------------------------------------------------------

import os
import hashlib
import time
import random
import threading
import numpy as np
import tkinter as tk
import sounddevice as sd
import soundfile as sf
from kittentts import KittenTTS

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
# 2️⃣  API credentials & clients
# ----------------------------------------------------------------------
ELEVEN_API_KEY = (
    os.getenv("ELEVEN_API_KEY")
    or os.getenv("eleven_labs_api_key")
    or ""
).strip()
ELEVEN = ElevenLabs(api_key=ELEVEN_API_KEY)
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "https://ollama.com").strip()
OLLAMA_AUTH = os.getenv("OLLAMA_AUTH", "").strip()
OLLAMA_CLIENT = ollama.Client(
    host=OLLAMA_HOST,
    headers={"Authorization": OLLAMA_AUTH} if OLLAMA_AUTH else {},
)

# ----------------------------------------------------------------------
# 3️⃣  Helper – transcription via ElevenLabs
# ----------------------------------------------------------------------
def transcribe_audio(file_path: str) -> tuple[str, float]:
    """Upload a WAV file to ElevenLabs and return the plain‑text transcript."""
    print("🔍 Transcribing with ElevenLabs…")
    start = time.time()
    with open(file_path, "rb") as f:
        result = ELEVEN.speech_to_text.convert(
            file=f, model_id="scribe_v1"
        )
    elapsed = time.time() - start
    print(f"🕒 Transcription took {elapsed:.2f}s → {result.text}")
    return result.text, elapsed


# ----------------------------------------------------------------------
# 4️⃣  Global data (questions, UI flags, folders)
# ----------------------------------------------------------------------
PART_INTROS = {
    "Part 1": "In part one, I asked you some personal questions.",
    "Part 2": "We're going to move to part two. In part two, I will give you a topic, and I'd like you to talk about it for up to two minutes. You will have one minute to think about what you're going to say. You can make some notes to help if you wish.",
    "Part 3": "In part two you talked about a time when you started using a new technological device. Now in this part I want to ask you some questions related to this topic.",
}

QA_DICT = {
    "Who is your best friend?": {"part": "Part 1", "time_range": "20-30 seconds", "intro": "Let's talk about friends."},
    "Are you still friends with people from your childhood?": {"part": "Part 1", "time_range": "20-30 seconds"},
    "Do you prefer spending time with family or friends?": {"part": "Part 1", "time_range": "20-30 seconds"},

    "Where do you usually watch TV programs or shows?": {"part": "Part 1", "time_range": "20-30 seconds", "intro": "Let's talk about television programs now."},
    "What's your favorite TV program or show?": {"part": "Part 1", "time_range": "20-30 seconds"},
    "Do you think you will watch more TV or fewer TV programs or shows in the future?": {"part": "Part 1", "time_range": "20-30 seconds"},

    "Are you happy to be the age you are now?": {"part": "Part 1", "time_range": "20-30 seconds", "intro": "Now let's move on to talk about age."},
    "When you were a child, did you think a lot about your future?": {"part": "Part 1", "time_range": "20-30 seconds"},
    "Do you think you have changed as you have got older?": {"part": "Part 1", "time_range": "20-30 seconds"},

    "Describe a time when you started using a new technological device (e.g. a new computer or phone).": {
        "part": "Part 2",
        "time_range": "90-120 seconds",
        "cue_points": [
            "What device you started using",
            "Why you started using this device",
            "How easy or difficult it was to use",
            "And explain how helpful this device was to you",
        ],
    },

    "What is the best age for children to start computer lessons?": {"part": "Part 3", "time_range": "40-60 seconds", "intro": "First let's consider technology and education."},
    "Do you think that schools should use more technology to help children learn?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "Do you agree or disagree that computers will replace teachers one day?": {"part": "Part 3", "time_range": "40-60 seconds"},

    "How much has technology improved the way we communicate with each other?": {"part": "Part 3", "time_range": "40-60 seconds", "intro": "Now let's talk about technology and society."},
    "Do you agree that there are still many major technological innovations to be made?": {"part": "Part 3", "time_range": "40-60 seconds"},
    "Could you suggest some reasons why some people are deciding to reduce their use of technology?": {"part": "Part 3", "time_range": "40-60 seconds"},
}

QUESTIONS = list(QA_DICT.keys())
questions = QUESTIONS          # alias for backward‑compatibility
PART_FIRST_DISPLAYED = {"Part 1": False, "Part 2": False, "Part 3": False}


def _resolve_answers_folder() -> str:
    override = os.getenv("IELTS_ANSWERS_DIR", "").strip()
    if override:
        return str(_IELTSAuthPath(override).expanduser().resolve())
    if getattr(_ielts_auth_sys, "frozen", False):
        return str(_IELTSAuthPath(_ielts_auth_sys.executable).resolve().parent / "answers")
    return str(_IELTSAuthPath(__file__).resolve().parents[2] / "answers")


ANSWERS_FOLDER = _resolve_answers_folder()
os.environ.setdefault("IELTS_ANSWERS_DIR", ANSWERS_FOLDER)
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
        "Provide examiner-style feedback. Use these headings exactly:\n"
        "Fluency & Coherence:\n"
        "Lexical Resource (Vocabulary):\n"
        "Grammar:\n"
        "Pronunciation:\n"
        "Overall:\n\n"
        "If pronunciation cannot be judged confidently from the transcript, say that audio review is needed instead of inventing a score.\n\n"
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
        "Provide examiner-style feedback. Use these headings exactly:\n"
        "Fluency & Coherence:\n"
        "Lexical Resource (Vocabulary):\n"
        "Grammar:\n"
        "Pronunciation:\n"
        "Overall:\n\n"
        "If pronunciation cannot be judged confidently from the transcript, say that audio review is needed instead of inventing a score.\n\n"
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
        "Provide examiner-style feedback. Use these headings exactly:\n"
        "Fluency & Coherence:\n"
        "Lexical Resource (Vocabulary):\n"
        "Grammar:\n"
        "Pronunciation:\n"
        "Overall:\n\n"
        "If pronunciation cannot be judged confidently from the transcript, say that audio review is needed instead of inventing a score.\n\n"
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
processing_lock = threading.Lock()
processing_started: set[int] = set()
processing_threads: list[threading.Thread] = []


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
    recording = True
    recorded_chunks = []
    current_wav_path = filename
    current_answer_index = answer_index
    silence_start_time = None

    stream = sd.InputStream(samplerate=fs, channels=1, callback=audio_callback)
    stream.start()


def stop_recording(_unused: str | None = None) -> None:
    """Stop the stream, write the wav file, and cancel any active timer."""
    global recording, stream, recorded_chunks, timer_after_id, current_wav_path
    if not recording:
        return

    recording = False
    if stream:
        stream.stop()
        stream.close()
        stream = None

    if recorded_chunks:
        data = np.concatenate(recorded_chunks, axis=0)
        sf.write(current_wav_path, data, fs)

    if timer_after_id:
        root.after_cancel(timer_after_id)
        timer_after_id = None
    # **do NOT reset** current_wav_path – it is needed later for feedback.


def audio_callback(indata, frames, time_info, status) -> None:
    """Collect audio chunks and watch for a 5‑second silence block."""
    global recorded_chunks, recording, silence_start_time, timer_after_id

    if not recording:
        return

    recorded_chunks.append(indata.copy())

    # ---- silence detection -----------------------------------------
    rms = np.sqrt(np.mean(indata**2))
    if rms > silence_threshold:
        silence_start_time = None
        return

    # quiet chunk
    if silence_start_time is None:
        silence_start_time = time.time()
    elif time.time() - silence_start_time >= silence_duration:
        # ---- 5 seconds of silence → treat as “skip” ----------------
        def trigger_skip():
            finish_current_answer_and_continue()

        # cancel any normal countdown first
        if timer_after_id:
            root.after_cancel(timer_after_id)
            timer_after_id = None

        # schedule the skip on the main thread
        root.after(0, trigger_skip)

        silence_start_time = None  # avoid re‑triggering


def countdown(seconds: int, mode: str = "Time", callback=None) -> None:
    """Display a simple second‑by‑second counter in the GUI."""
    global timer_after_id

    if timer_after_id:
        root.after_cancel(timer_after_id)
        timer_after_id = None

    def tick(remaining: int):
        global timer_after_id
        if remaining >= 0:
            timer_label.config(text=f"{mode}: {remaining} s")
            timer_after_id = root.after(1000, lambda: tick(remaining - 1))
        elif callback:
            callback()

    tick(seconds)


def animate_circle():
    """Very small pulsing animation for the “recording” circle."""
    if recording:
        for step in range(1, 6):
            canvas.scale(circle, 100, 100, 1 + step * 0.01, 1 + step * 0.01)
            root.update()
            time.sleep(0.02)
        for step in range(5, 0, -1):
            canvas.scale(circle, 100, 100, 1 - step * 0.01, 1 - step * 0.01)
            root.update()
            time.sleep(0.02)
    root.after(50, animate_circle)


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
    label.config(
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


def start_part2_speaking(question: str, answer_index: int):
    """Begin the speaking phase for a Part 2 question."""
    global open_button

    if open_button and open_button.winfo_exists():
        open_button.destroy()

    # pick a random duration inside the allowed range
    min_sec, max_sec = map(
        int,
        [s.strip().split()[0] for s in QA_DICT[question]["time_range"].split("-")]
    )
    duration = random.randint(min_sec, max_sec)

    label.config(text=f"Now speak on this topic for {duration} seconds:\n\n{question}")
    speak(f"Now speak on this topic for {duration} seconds.")
    predownload_upcoming_audio(answer_index + 1, count=4)

    wav_path = os.path.join(ANSWERS_FOLDER, f"answer_{answer_index}.wav")
    start_recording(wav_path, answer_index)

    countdown(
        duration,
        mode="Speaking",
        callback=finish_current_answer_and_continue,
    )


def schedule_part2_preparation(question: str, answer_index: int):
    """
    Called when a Part 2 question first appears.
    1️⃣ minute preparation → then call ``start_part2_speaking``.
    """
    show_part2_cue(question)
    countdown(60, mode="Preparation", callback=lambda: start_part2_speaking(question, answer_index))


# ----------------------------------------------------------------------
# 1️⃣1️⃣  Core pipeline – transcription → LLM → store result
# ----------------------------------------------------------------------
answers_log = []  # list of dicts with all info about each answer


def clean_for_tts(raw: str) -> str:
    """Strip characters that confuse TTS playback and normalise whitespace."""
    for ch in "[]{}<>:->":
        raw = raw.replace(ch, "")
    # collapse multiple spaces / line‑breaks into a single space
    return " ".join(raw.split())


def launch_feedback_for_current_answer():
    """Spawn a background thread that runs transcription + LLM feedback."""
    global current_wav_path, current_answer_index

    wav_path = current_wav_path
    answer_index = current_answer_index
    current_wav_path = None
    current_answer_index = None

    if wav_path is None or answer_index is None:
        return

    with processing_lock:
        if answer_index in processing_started:
            return
        processing_started.add(answer_index)

    thread = threading.Thread(target=process_answer, args=(wav_path, answer_index), daemon=True)
    processing_threads.append(thread)
    thread.start()


def process_answer(wav_path: str, answer_index: int) -> None:
    """Transcribe, request LLM feedback, store everything in ``answers_log``."""
    transcript, _ = transcribe_audio(wav_path)
    part = QA_DICT[questions[answer_index]]["part"]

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
        "question": questions[answer_index],
        "part": part,
        "wav_path": wav_path,
        "transcript": transcript,
        "proofread_text": proofread_text,
        "feedback_raw": f"{content_fb}\n\n{language_fb}",
        "feedback_clean": clean_for_tts(f"{content_fb}\n\n{language_fb}"),
    }
    answers_log.append(entry)


# ----------------------------------------------------------------------
# 1️⃣2️⃣  Navigation helpers (question → next)
# ----------------------------------------------------------------------
i = 0  # current question index (global)


def finish_current_answer_and_continue():
    """Stop the active recording, process it once, and move to the next question."""
    if not recording and current_wav_path is None:
        return

    stop_recording()
    launch_feedback_for_current_answer()
    next_question()


def next_question():
    """Advance to the next question, set up TTS/recording or the Part 2 flow."""
    global i

    if i >= len(questions):
        # ---- all finished -------------------------------------------------
        speak("Now we finish the IELTS test.")
        for thread in list(processing_threads):
            if thread.is_alive():
                thread.join()
        generate_final_summary()
        return

    answer_index = i
    q = questions[answer_index]
    part = QA_DICT[q]["part"]
    predownload_upcoming_audio(answer_index, count=4)

    # ----- show part intro once -------------------------------------------------
    if not PART_FIRST_DISPLAYED[part]:
        intro_dur = speak(PART_INTROS[part])
        print(f"[TTS] {part} intro took {intro_dur:.2f}s")
        PART_FIRST_DISPLAYED[part] = True

    # ----- compute max speaking time --------------------------------------------
    tr = QA_DICT[q]["time_range"]
    max_seconds = int(tr.split("-")[-1].split()[0]) if "-" in tr else int(tr.split()[0])

    label.config(text=f"{part}: {q}")

    # ----- Part 2 has a special workflow ----------------------------------------
    if part == "Part 2":
        schedule_part2_preparation(q, answer_index)
        i += 1
        return

    # ----- Normal parts (1 & 3) ------------------------------------------------
    def tts_and_record(question: str, idx: int, allowed_seconds: int):
        tts_dur = speak(question)
        print(f"[TTS] Question took {tts_dur:.2f}s")
        predownload_upcoming_audio(idx + 1, count=4)
        wav_file = os.path.join(ANSWERS_FOLDER, f"answer_{idx}.wav")
        start_recording(wav_file, idx)

        countdown(
            allowed_seconds,
            mode="Speaking",
            callback=finish_current_answer_and_continue,
        )

    threading.Thread(
        target=tts_and_record,
        args=(q, answer_index, max_seconds),
        daemon=True,
    ).start()
    i += 1


def proceed_to_next():
    """Called by the Skip / Next button - stops recording and moves on."""
    global timer_after_id

    if recording or current_wav_path is not None:
        finish_current_answer_and_continue()
        return

    if timer_after_id:
        try:
            root.after_cancel(timer_after_id)
        except tk.TclError:
            pass
        timer_after_id = None
    next_question()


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
    """Gather the six strings that the final‑summary prompt expects."""
    parts = {
        "part1_content": "",
        "part1_language": "",
        "part2_content": "",
        "part2_language": "",
        "part3_content": "",
        "part3_language": "",
    }

    for entry in answers_log:
        # split once – we stored feedback as "<content>\\n\\n<language>"
        content_fb, language_fb = entry["feedback_raw"].split("\n\n", 1)
        key_base = f"part{entry['part'][-1]}"          # "part1", "part2", "part3"
        parts[f"{key_base}_content"]  += content_fb.strip() + "\n\n"
        parts[f"{key_base}_language"] += language_fb.strip() + "\n\n"

    for k in parts:
        parts[k] = parts[k].strip()   # remove trailing new‑lines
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
    print(f"[OK] Feedback saved to -> {reports['feedback_txt']}")
    print(f"[OK] Feedback table CSV -> {reports['feedback_csv']}")
    print(f"[OK] Feedback table HTML -> {reports['feedback_html']}")
    return reports


def finish_after_results() -> None:
    """Mark speaking complete and close after the user reviews the table."""
    completion_marker = os.getenv("IELTS_SKILL_COMPLETION_MARKER", "").strip()
    if completion_marker:
        try:
            with open(completion_marker, "w", encoding="utf-8") as marker_file:
                marker_file.write("completed\n")
        except OSError:
            pass
    root.destroy()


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
    show_speaking_results(root, answers_log, reports, on_close=finish_after_results)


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
    text="✅ Skip / Next Question",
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
animate_circle()
next_question()
root.mainloop()


# ----------------------------------------------------------------------
# 1️⃣7️⃣  Utility: pretty‑print all prompt objects (optional)
# ----------------------------------------------------------------------
def print_full_feedback():
    print("\n===== Part 1 Content Prompt =====\n", part1_content_prompt)
    print("\n===== Part 1 Language Prompt =====\n", part1_language_prompt)
    print("\n===== Part 2 Content Prompt =====\n", part2_content_prompt)
    print("\n===== Part 2 Language Prompt =====\n", part2_language_prompt)
    print("\n===== Part 3 Content Prompt =====\n", part3_content_prompt)
    print("\n===== Part 3 Language Prompt =====\n", part3_language_prompt)
    print("\n===== FINAL SUMMARY PROMPT (full) =====\n", FINAL_SUMMARY_PROMPT)

# Uncomment the next line if you want the prompts printed on start‑up:
# print_full_feedback()
