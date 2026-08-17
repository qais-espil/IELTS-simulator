import os
import re
import json
import warnings
from difflib import SequenceMatcher

import numpy as np
import pandas as pd
import torch
import torchaudio

from torchaudio.pipelines import MMS_FA
from transformers import AutoProcessor, AutoModelForCTC
from phonemizer.backend import EspeakBackend
from phonemizer.separator import Separator

warnings.filterwarnings("ignore")

SENTENCE_STRESS_THRESHOLD = 0.60
PAUSE_THRESHOLD_SEC = 0.08
MIN_F0 = 60.0
MAX_F0 = 350.0
FRAME_TIME = 0.01
WIN_LENGTH = 30

def normalize_words_keep_apostrophe(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"[^a-z' ]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def normalize_alignment_text(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = text.replace("'", "")
    text = re.sub(r"[^a-z ]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def normalize_hyp_text(text: str) -> str:
    text = text.lower().replace("’", "'")
    text = re.sub(r"[^a-z' ]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def clamp01(x):
    return float(max(0.0, min(1.0, x)))

def safe_round(x, nd=4):
    if x is None:
        return None
    return round(float(x), nd)

def minmax_norm(values):
    arr = np.array(values, dtype=float)
    if len(arr) == 0:
        return arr
    vmin, vmax = np.min(arr), np.max(arr)
    if np.isclose(vmin, vmax):
        return np.full_like(arr, 0.5, dtype=float)
    return (arr - vmin) / (vmax - vmin)

def softmax(x):
    x = np.array(x, dtype=float)
    x = x - np.max(x)
    ex = np.exp(x)
    return ex / np.sum(ex)

def load_audio_mono(path):
    wav, sr = torchaudio.load(path)
    if wav.size(0) > 1:
        wav = wav.mean(dim=0, keepdim=True)
    return wav, sr

def resample_if_needed(wav, sr, target_sr):
    if sr == target_sr:
        return wav, sr
    return torchaudio.functional.resample(wav, sr, target_sr), target_sr

def slice_audio(wav, sr, start_sec, end_sec):
    s = max(0, int(round(start_sec * sr)))
    e = min(wav.size(1), int(round(end_sec * sr)))
    if e <= s:
        e = min(wav.size(1), s + 1)
    return wav[:, s:e]

def rms_energy(seg):
    if seg is None or seg.numel() == 0:
        return None
    return float(torch.sqrt(torch.mean(seg.float() ** 2)).item())

def median_f0(seg, sr):
    if seg is None or seg.numel() < int(0.05 * sr):
        return None
    try:
        pitch = torchaudio.functional.detect_pitch_frequency(seg.float(), sample_rate=sr)
        vals = pitch.detach().cpu().reshape(-1).numpy()
        vals = vals[np.isfinite(vals)]
        vals = vals[(vals >= 50.0) & (vals <= 400.0)]
        if len(vals) == 0:
            return None
        return float(np.median(vals))
    except Exception:
        return None

PHONE_SEP = Separator(phone=" ", word=" | ", syllable="")
phon_backend = EspeakBackend(
    language="en-us",
    with_stress=True,
    preserve_punctuation=False,
    language_switch="remove-flags",
)

VOWEL_MARKERS = {
    "a", "e", "i", "o", "u", "y",
    "æ", "ɑ", "ɒ", "ʌ", "ə", "ɚ", "ɝ", "ɛ", "ɜ", "ɞ", "ɪ", "i", "ʊ", "u", "ɔ", "o", "ø", "œ", "ɐ", "ɨ", "ᵻ"
}

def phonemize_word(word: str) -> str:
    if word is None or word == "":
        return ""
    out = phon_backend.phonemize([word], separator=PHONE_SEP, strip=True)
    return out[0].strip()

def clean_phone_for_vowel_test(phone: str) -> str:
    return phone.replace("ˈ", "").replace("ˌ", "").strip()

def is_vowel_phone(phone: str) -> bool:
    core = clean_phone_for_vowel_test(phone)
    return any(v in core for v in VOWEL_MARKERS)

def split_ipa_to_syllables(ipa: str):
    phones = [p for p in ipa.split() if p.strip()]
    if not phones:
        return []
    syllables = []
    current = []
    current_has_vowel = False
    for p in phones:
        p_is_vowel = is_vowel_phone(p)
        if p_is_vowel and current_has_vowel:
            syllables.append(current)
            current = [p]
            current_has_vowel = True
        else:
            current.append(p)
            current_has_vowel = current_has_vowel or p_is_vowel
    if current:
        syllables.append(current)
    return syllables

def expected_primary_syllable_index(syllables):
    for i, syl in enumerate(syllables):
        if any("ˈ" in p for p in syl):
            return i
    return None

def syllable_bounds_from_word(start_sec, end_sec, syllables):
    dur = max(0.0, end_sec - start_sec)
    if dur == 0 or len(syllables) == 0:
        return [(start_sec, end_sec)] * len(syllables)
    weights = np.array([max(1, len(s)) for s in syllables], dtype=float)
    weights = weights / weights.sum()
    bounds = []
    cur = start_sec
    for i, w in enumerate(weights):
        nxt = end_sec if i == len(syllables) - 1 else cur + dur * float(w)
        bounds.append((cur, nxt))
        cur = nxt
    return bounds

def align_word_sequences(ref_words, hyp_words):
    pairs = []
    sm = SequenceMatcher(a=ref_words, b=hyp_words)
    ref_idx = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for r, h in zip(ref_words[i1:i2], hyp_words[j1:j2]):
                pairs.append({"ref_word_index": ref_idx, "ref_word": r, "hyp_word": h, "word_status": "ok"})
                ref_idx += 1
        elif tag == "replace":
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                r = ref_words[i1 + k] if (i1 + k) < i2 else None
                h = hyp_words[j1 + k] if (j1 + k) < j2 else None
                status = "word_diff"
                if r is None:
                    status = "inserted_word"
                elif h is None:
                    status = "deleted_word"
                pairs.append({"ref_word_index": ref_idx if r is not None else None, "ref_word": r, "hyp_word": h, "word_status": status})
                if r is not None:
                    ref_idx += 1
        elif tag == "delete":
            for r in ref_words[i1:i2]:
                pairs.append({"ref_word_index": ref_idx, "ref_word": r, "hyp_word": None, "word_status": "deleted_word"})
                ref_idx += 1
        elif tag == "insert":
            for h in hyp_words[j1:j2]:
                pairs.append({"ref_word_index": None, "ref_word": None, "hyp_word": h, "word_status": "inserted_word"})
    return pairs

def phone_alignment_and_score(ref_ipa, hyp_ipa):
    ref_phones = [p for p in ref_ipa.split() if p.strip()]
    hyp_phones = [p for p in hyp_ipa.split() if p.strip()]
    rows = []
    subs = dels = ins = oks = 0
    sm = SequenceMatcher(a=ref_phones, b=hyp_phones)
    align_idx = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for rp, hp in zip(ref_phones[i1:i2], hyp_phones[j1:j2]):
                rows.append({"phone_index_in_alignment": align_idx, "ref_phone": rp, "hyp_phone": hp, "phone_status": "ok"})
                oks += 1
                align_idx += 1
        elif tag == "replace":
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                rp = ref_phones[i1 + k] if (i1 + k) < i2 else None
                hp = hyp_phones[j1 + k] if (j1 + k) < j2 else None
                status = "sub"
                if rp is None:
                    status = "ins"; ins += 1
                elif hp is None:
                    status = "del"; dels += 1
                else:
                    subs += 1
                rows.append({"phone_index_in_alignment": align_idx, "ref_phone": rp, "hyp_phone": hp, "phone_status": status})
                align_idx += 1
        elif tag == "delete":
            for rp in ref_phones[i1:i2]:
                rows.append({"phone_index_in_alignment": align_idx, "ref_phone": rp, "hyp_phone": None, "phone_status": "del"})
                dels += 1
                align_idx += 1
        elif tag == "insert":
            for hp in hyp_phones[j1:j2]:
                rows.append({"phone_index_in_alignment": align_idx, "ref_phone": None, "hyp_phone": hp, "phone_status": "ins"})
                ins += 1
                align_idx += 1
    denom = max(1, len(ref_phones))
    score = max(0.0, 1.0 - (subs + dels + ins) / denom)
    return rows, {
        "n_ref_phones": len(ref_phones),
        "n_hyp_phones": len(hyp_phones),
        "n_ok": oks,
        "n_sub": subs,
        "n_del": dels,
        "n_ins": ins,
        "pronunciation_score_proxy": score,
    }

def smooth_array(x, k=5):
    if len(x) < k:
        return x
    kernel = np.ones(k) / k
    return np.convolve(x, kernel, mode="same")

def compute_pitch_track(wav, sr):
    pitch = torchaudio.functional.detect_pitch_frequency(
        wav.float(), sample_rate=sr, frame_time=FRAME_TIME, win_length=WIN_LENGTH
    )
    f0 = pitch.squeeze(0).detach().cpu().numpy().astype(float)
    f0[(f0 < MIN_F0) | (f0 > MAX_F0)] = np.nan
    times = np.arange(len(f0)) * FRAME_TIME
    return times, f0

def classify_global_contour(f0_valid):
    if len(f0_valid) < 5:
        return "unknown"
    n = len(f0_valid)
    k = max(1, int(0.2 * n))
    start_med = np.median(f0_valid[:k])
    end_med = np.median(f0_valid[-k:])
    diff = end_med - start_med
    if diff > 12:
        return "rising"
    elif diff < -12:
        return "falling"
    return "level/mixed"

def classify_final_contour(f0_valid):
    if len(f0_valid) < 8:
        return "unknown"
    n = len(f0_valid)
    tail = f0_valid[max(0, int(0.75 * n)):]
    if len(tail) < 4:
        return "unknown"
    x = np.arange(len(tail))
    slope = np.polyfit(x, tail, 1)[0]
    if slope > 1.2:
        return "final_rise"
    elif slope < -1.2:
        return "final_fall"
    return "final_level"

def count_pitch_peaks(f0_valid):
    if len(f0_valid) < 5:
        return 0
    peaks = 0
    for i in range(1, len(f0_valid) - 1):
        if f0_valid[i] > f0_valid[i - 1] and f0_valid[i] > f0_valid[i + 1]:
            peaks += 1
    return int(peaks)

def intonation_score_proxy(f0_valid):
    if len(f0_valid) < 5:
        return None
    rng = np.percentile(f0_valid, 90) - np.percentile(f0_valid, 10)
    std = np.std(f0_valid)
    score = 0.5 * min(rng / 80.0, 1.0) + 0.5 * min(std / 30.0, 1.0)
    return float(max(0.0, min(1.0, score)))


FILLER_TOKENS = {"uh", "um", "er", "erm", "ah", "hmm", "eh"}
AUDIO_EVENT_PATTERN = re.compile(r"(?:\([^)]*\)|\[[^\]]*\])")


def sanitize_transcript_for_alignment(text: str) -> str:
    """Remove transcript-only event tags before forced alignment.

    Hesitation tokens such as ``uh`` and ``um`` are deliberately retained so
    the fluency analyser can count them.  They are excluded later from
    pronunciation and stress-error lists.  ``oh`` is not treated as a filler
    because it can carry real meaning (for example, "Oh, I see").
    """
    text = (text or "").replace("’", "'")
    text = AUDIO_EVENT_PATTERN.sub(" ", text)
    # Keep hesitation tokens in the alignment transcript so they can be counted
    # for Fluency & Coherence.  They are excluded later from pronunciation
    # error lists and student-facing HMamba tables.
    text = re.sub(r"\b([A-Za-z])\s*[-–—]\s*(?=[A-Za-z])", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


class PronunciationAnalyzer:
    """Load the alignment/ASR models once, then analyze many answers."""

    def __init__(self, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print("PronunciationAnalyzer device:", self.device)
        self.fa_bundle = MMS_FA
        self.fa_model = self.fa_bundle.get_model(with_star=False).to(self.device)
        self.fa_model.eval()
        self.fa_tokenizer = self.fa_bundle.get_tokenizer()
        self.fa_aligner = self.fa_bundle.get_aligner()
        self.asr_model_name = "facebook/wav2vec2-base-960h"
        self.asr_processor = AutoProcessor.from_pretrained(self.asr_model_name)
        self.asr_model = AutoModelForCTC.from_pretrained(self.asr_model_name).to(self.device)
        self.asr_model.eval()

    def _empty_report(self, audio_path: str, raw_transcript: str, out_dir: str, reason: str):
        os.makedirs(out_dir, exist_ok=True)
        word_path = os.path.join(out_dir, "full_word_report.csv")
        phone_path = os.path.join(out_dir, "full_phone_report.csv")
        syll_path = os.path.join(out_dir, "full_syllable_report.csv")
        inton_path = os.path.join(out_dir, "intonation_report.json")
        json_path = os.path.join(out_dir, "full_pronunciation_report.json")
        pd.DataFrame(columns=[
            "word_index", "word", "start", "end", "duration", "ipa",
            "n_syllables", "expected_primary_syllable",
            "observed_primary_syllable", "word_stress_ok",
            "word_stress_score", "word_rms", "word_f0", "hyp_word",
            "hyp_ipa", "word_status", "pronunciation_score_proxy",
            "n_ref_phones", "n_hyp_phones", "n_ok_phones",
            "n_sub_phones", "n_del_phones", "n_ins_phones",
            "sentence_stress_score", "sentence_stress_binary",
        ]).to_csv(word_path, index=False)
        pd.DataFrame(columns=[
            "word_index", "ref_word", "hyp_word",
            "phone_index_in_alignment", "ref_phone", "hyp_phone",
            "phone_status",
        ]).to_csv(phone_path, index=False)
        pd.DataFrame(columns=[
            "word_index", "word", "syllable_index", "syllable_phones",
            "start", "end", "duration", "rms", "f0",
            "prominence_raw", "expected_primary", "observed_primary",
        ]).to_csv(syll_path, index=False)
        inton = {
            "audio_path": audio_path,
            "voiced_fraction": 0.0,
            "global_contour": "unknown",
            "final_contour": "unknown",
            "intonation_score_proxy": None,
        }
        with open(inton_path, "w", encoding="utf-8") as f:
            json.dump(inton, f, indent=2, ensure_ascii=False)
        report = {
            "audio_path": audio_path,
            "transcript_original": raw_transcript,
            "transcript_normalized_words": "",
            "transcript_alignment_text": "",
            "asr_hypothesis": "",
            "word_report_csv": word_path,
            "phone_report_csv": phone_path,
            "syllable_report_csv": syll_path,
            "intonation_report_json": inton_path,
            "sentence_stress_threshold": SENTENCE_STRESS_THRESHOLD,
            "summary": {
                "n_words": 0,
                "n_syllables": 0,
                "speech_window_sec": 0.0,
                "pause_count": 0,
                "total_pause_sec": 0.0,
                "mean_pause_sec": 0.0,
                "speaking_rate_words_per_sec": 0.0,
                "articulation_rate_syll_per_sec": 0.0,
                "word_duration_cv": None,
                "syllable_nPVI": None,
                "stress_interval_cv": None,
                "flow_proxy_score": 0.0,
                "rhythm_proxy_score": None,
                "overall_pronunciation_score_proxy": None,
                "top_sentence_stress_words": [],
                "analysis_warning": reason,
            },
            "intonation": inton,
            "words": [],
            "syllables": [],
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        return report

    def analyze(self, audio_path: str, transcript: str, out_dir: str) -> dict:
        raw_transcript = (transcript or "").strip()
        alignment_transcript = sanitize_transcript_for_alignment(raw_transcript)
        if not alignment_transcript:
            return self._empty_report(
                audio_path,
                raw_transcript,
                out_dir,
                "No rateable speech remained after removing transcript-only audio events.",
            )
        os.makedirs(out_dir, exist_ok=True)
        AUDIO_PATH = audio_path
        RAW_TRANSCRIPT = raw_transcript
        TRANSCRIPT = alignment_transcript
        OUT_DIR = out_dir
        WORD_REPORT_CSV = os.path.join(OUT_DIR, "full_word_report.csv")
        PHONE_REPORT_CSV = os.path.join(OUT_DIR, "full_phone_report.csv")
        SYLL_REPORT_CSV = os.path.join(OUT_DIR, "full_syllable_report.csv")
        JSON_REPORT = os.path.join(OUT_DIR, "full_pronunciation_report.json")
        INTON_JSON = os.path.join(OUT_DIR, "intonation_report.json")
        device = self.device
        fa_bundle = self.fa_bundle
        fa_model = self.fa_model
        fa_tokenizer = self.fa_tokenizer
        fa_aligner = self.fa_aligner
        asr_processor = self.asr_processor
        asr_model = self.asr_model
        wav_orig, sr_orig = load_audio_mono(AUDIO_PATH)

        wav_fa, sr_fa = resample_if_needed(wav_orig, sr_orig, fa_bundle.sample_rate)
        alignment_text = normalize_alignment_text(TRANSCRIPT)
        ref_words_original = normalize_words_keep_apostrophe(TRANSCRIPT).split()
        ref_words_alignment = alignment_text.split()


        chars_all = list(alignment_text)
        chars_no_space = [c for c in chars_all if c != " "]

        with torch.inference_mode():
            emissions, _ = fa_model(wav_fa.to(device))
            tokenized = fa_tokenizer(chars_no_space)
            token_spans_nested = fa_aligner(emissions[0], tokenized)

        char_spans = []
        for seq in token_spans_nested:
            if len(seq) != 1:
                raise ValueError(f"Expected 1 TokenSpan per char, got {len(seq)}")
            char_spans.append(seq[0])

        num_frames = emissions.size(1)
        samples_per_frame = wav_fa.size(1) / num_frames

        char_rows = []
        j = 0
        for i, ch in enumerate(chars_all):
            if ch == " ":
                char_rows.append({"index": i, "char": " ", "start": None, "end": None})
            else:
                span = char_spans[j]
                start_sec = float(int(span.start * samples_per_frame) / sr_fa)
                end_sec = float(int(span.end * samples_per_frame) / sr_fa)
                char_rows.append({"index": i, "char": ch, "start": start_sec, "end": end_sec})
                j += 1

        aligned_word_rows = []
        current = []
        for row in char_rows:
            if row["char"] == " ":
                if current:
                    aligned_word_rows.append({
                        "aligned_word": "".join(x["char"] for x in current),
                        "start": current[0]["start"],
                        "end": current[-1]["end"],
                    })
                    current = []
            else:
                current.append(row)
        if current:
            aligned_word_rows.append({
                "aligned_word": "".join(x["char"] for x in current),
                "start": current[0]["start"],
                "end": current[-1]["end"],
            })

        if len(aligned_word_rows) != len(ref_words_alignment):
            raise RuntimeError(f"Forced alignment mismatch: {len(aligned_word_rows)} vs {len(ref_words_alignment)}")


        wav_asr, _ = resample_if_needed(wav_orig, sr_orig, 16000)
        with torch.inference_mode():
            inputs = asr_processor(wav_asr.squeeze(0).cpu().numpy(), sampling_rate=16000, return_tensors="pt", padding=True)
            logits = asr_model(inputs.input_values.to(device)).logits
            pred_ids = torch.argmax(logits, dim=-1)
            hyp_text_raw = asr_processor.batch_decode(pred_ids)[0]

        hyp_text = normalize_hyp_text(hyp_text_raw)
        hyp_words = hyp_text.split()

        print("REF:", " ".join(ref_words_original))
        print("HYP:", hyp_text)

        word_pairs = align_word_sequences(ref_words_original, hyp_words)
        pair_by_ref_index = {p["ref_word_index"]: p for p in word_pairs if p["ref_word_index"] is not None}

        word_rows, syll_rows, phone_rows = [], [], []

        for wi, aw in enumerate(aligned_word_rows):
            ref_word = ref_words_original[wi]
            start_sec, end_sec = aw["start"], aw["end"]
            dur = max(0.0, end_sec - start_sec)
            seg = slice_audio(wav_orig, sr_orig, start_sec, end_sec)

            ref_ipa = phonemize_word(ref_word)
            syllables = split_ipa_to_syllables(ref_ipa)
            n_syllables = len(syllables)
            expected_idx = expected_primary_syllable_index(syllables)

            pair = pair_by_ref_index.get(wi, None)
            hyp_word = pair["hyp_word"] if pair is not None else None
            word_status = pair["word_status"] if pair is not None else "deleted_word"
            hyp_ipa = phonemize_word(hyp_word) if hyp_word else ""

            phone_align_rows, phone_stats = phone_alignment_and_score(ref_ipa, hyp_ipa)
            for pr in phone_align_rows:
                phone_rows.append({"word_index": wi, "ref_word": ref_word, "hyp_word": hyp_word, **pr})

            word_rms = rms_energy(seg)
            word_f0 = median_f0(seg, sr_orig)

            syll_bounds = syllable_bounds_from_word(start_sec, end_sec, syllables)
            syl_feature_rows = []
            for si, (syl, (ss, ee)) in enumerate(zip(syllables, syll_bounds)):
                syl_seg = slice_audio(wav_orig, sr_orig, ss, ee)
                syl_feature_rows.append({
                    "word_index": wi,
                    "word": ref_word,
                    "syllable_index": si,
                    "syllable_phones": " ".join(syl),
                    "start": ss,
                    "end": ee,
                    "duration": max(0.0, ee - ss),
                    "rms": rms_energy(syl_seg),
                    "f0": median_f0(syl_seg, sr_orig),
                    "prominence_raw": None,
                    "expected_primary": 1 if (expected_idx is not None and si == expected_idx) else (0 if expected_idx is not None else None),
                    "observed_primary": None,
                })

            observed_idx = 0 if n_syllables > 0 else None
            word_stress_ok = None
            word_stress_score = None

            if n_syllables > 1 and expected_idx is not None:
                syl_durs = [r["duration"] for r in syl_feature_rows]
                syl_rmss = [0.0 if r["rms"] is None else r["rms"] for r in syl_feature_rows]
                f0_vals = [r["f0"] for r in syl_feature_rows if r["f0"] is not None]
                f0_fill = float(np.median(f0_vals)) if len(f0_vals) else 0.0
                syl_f0s = [f0_fill if r["f0"] is None else r["f0"] for r in syl_feature_rows]

                dur_n = minmax_norm(np.log(np.array(syl_durs) + 1e-4))
                rms_n = minmax_norm(syl_rmss)
                f0_n = minmax_norm(syl_f0s)

                raw = 0.45 * dur_n + 0.40 * rms_n + 0.15 * f0_n
                raw_centered = raw - np.mean(raw)
                probs = softmax(raw_centered * 3.0)

                observed_idx = int(np.argmax(probs))
                word_stress_ok = int(observed_idx == expected_idx)
                word_stress_score = float(probs[expected_idx])

                for si in range(len(syl_feature_rows)):
                    syl_feature_rows[si]["prominence_raw"] = float(raw_centered[si])
                    syl_feature_rows[si]["observed_primary"] = 1 if si == observed_idx else 0

            elif n_syllables == 1:
                observed_idx = 0
                for si in range(len(syl_feature_rows)):
                    syl_feature_rows[si]["observed_primary"] = None

            syll_rows.extend(syl_feature_rows)

            word_rows.append({
                "word_index": wi,
                "word": ref_word,
                "start": start_sec,
                "end": end_sec,
                "duration": dur,
                "ipa": ref_ipa,
                "n_syllables": n_syllables,
                "expected_primary_syllable": expected_idx,
                "observed_primary_syllable": observed_idx if n_syllables > 0 else None,
                "word_stress_ok": word_stress_ok,
                "word_stress_score": word_stress_score,
                "word_rms": word_rms,
                "word_f0": word_f0,
                "hyp_word": hyp_word,
                "hyp_ipa": hyp_ipa if hyp_word else "",
                "word_status": word_status,
                "pronunciation_score_proxy": phone_stats["pronunciation_score_proxy"],
                "n_ref_phones": phone_stats["n_ref_phones"],
                "n_hyp_phones": phone_stats["n_hyp_phones"],
                "n_ok_phones": phone_stats["n_ok"],
                "n_sub_phones": phone_stats["n_sub"],
                "n_del_phones": phone_stats["n_del"],
                "n_ins_phones": phone_stats["n_ins"],
            })

        dur_vals = [max(1e-4, r["duration"]) for r in word_rows]
        rms_vals = [0.0 if r["word_rms"] is None else r["word_rms"] for r in word_rows]
        f0_valid = [r["word_f0"] for r in word_rows if r["word_f0"] is not None]
        f0_fill = float(np.median(f0_valid)) if len(f0_valid) else 0.0
        f0_vals = [f0_fill if r["word_f0"] is None else r["word_f0"] for r in word_rows]

        dur_n = minmax_norm(np.log(np.array(dur_vals) + 1e-4))
        rms_n = minmax_norm(rms_vals)
        f0_n = minmax_norm(f0_vals)
        sent_scores = 0.45 * dur_n + 0.40 * rms_n + 0.15 * f0_n

        for i in range(len(word_rows)):
            word_rows[i]["sentence_stress_score"] = float(sent_scores[i])
            word_rows[i]["sentence_stress_binary"] = int(sent_scores[i] >= SENTENCE_STRESS_THRESHOLD)

        word_starts = [r["start"] for r in word_rows]
        word_ends = [r["end"] for r in word_rows]
        word_durs = [r["duration"] for r in word_rows]
        speech_start, speech_end = float(word_starts[0]), float(word_ends[-1])
        speech_window = max(1e-6, speech_end - speech_start)

        gaps = [max(0.0, word_rows[i + 1]["start"] - word_rows[i]["end"]) for i in range(len(word_rows) - 1)]
        pauses = [g for g in gaps if g >= PAUSE_THRESHOLD_SEC]
        total_pause = float(sum(pauses))
        mean_pause = float(np.mean(pauses)) if pauses else 0.0
        total_syllables = int(sum(max(1, r["n_syllables"]) for r in word_rows))
        artic_time = max(1e-6, speech_window - total_pause)

        speaking_rate_wps = len(word_rows) / speech_window
        articulation_rate_sps = total_syllables / artic_time
        word_duration_cv = float(np.std(word_durs) / max(np.mean(word_durs), 1e-6))

        syll_durations = [r["duration"] for r in syll_rows if r["duration"] is not None and r["duration"] > 0]
        if len(syll_durations) >= 2:
            pairs = []
            for a, b in zip(syll_durations[:-1], syll_durations[1:]):
                denom = (a + b) / 2.0
                if denom > 0:
                    pairs.append(abs(a - b) / denom)
            syllable_nPVI = 100.0 * float(np.mean(pairs)) if pairs else None
        else:
            syllable_nPVI = None

        stressed_centers = [(r["start"] + r["end"]) / 2.0 for r in word_rows if r["sentence_stress_binary"] == 1]
        if len(stressed_centers) >= 2:
            stress_intervals = np.diff(stressed_centers)
            stress_interval_cv = float(np.std(stress_intervals) / max(np.mean(stress_intervals), 1e-6))
            rhythm_proxy_score = clamp01(1.0 - min(stress_interval_cv, 1.0))
        else:
            stress_interval_cv = None
            rhythm_proxy_score = None

        pause_ratio = total_pause / speech_window
        flow_proxy_score = clamp01(1.0 - (0.55 * min(pause_ratio, 1.0) + 0.45 * min(word_duration_cv, 1.0)))
        overall_pron_proxy = float(np.mean([r["pronunciation_score_proxy"] for r in word_rows])) if word_rows else None

        top_sentence_stress = sorted(
            [{"word_index": r["word_index"], "word": r["word"], "score": r["sentence_stress_score"]} for r in word_rows],
            key=lambda x: x["score"],
            reverse=True
        )[:8]

        _, f0 = compute_pitch_track(wav_orig, sr_orig)
        voiced_mask = np.isfinite(f0)
        voiced_f0 = f0[voiced_mask]
        if len(voiced_f0) == 0:
            inton = {
                "audio_path": AUDIO_PATH,
                "voiced_fraction": 0.0,
                "f0_mean_hz": None,
                "f0_median_hz": None,
                "f0_std_hz": None,
                "f0_min_hz": None,
                "f0_max_hz": None,
                "f0_range_hz": None,
                "global_contour": "unknown",
                "final_contour": "unknown",
                "final_slope_hz_per_frame": None,
                "pitch_peak_count": 0,
                "intonation_score_proxy": None,
            }
        else:
            voiced_f0 = smooth_array(voiced_f0, k=5)
            tail = voiced_f0[max(0, int(0.75 * len(voiced_f0))):]
            final_slope = float(np.polyfit(np.arange(len(tail)), tail, 1)[0]) if len(tail) >= 4 else None
            f0_min = float(np.min(voiced_f0))
            f0_max = float(np.max(voiced_f0))
            inton = {
                "audio_path": AUDIO_PATH,
                "voiced_fraction": safe_round(np.mean(voiced_mask), 4),
                "f0_mean_hz": safe_round(np.mean(voiced_f0), 4),
                "f0_median_hz": safe_round(np.median(voiced_f0), 4),
                "f0_std_hz": safe_round(np.std(voiced_f0), 4),
                "f0_min_hz": safe_round(f0_min, 4),
                "f0_max_hz": safe_round(f0_max, 4),
                "f0_range_hz": safe_round(f0_max - f0_min, 4),
                "global_contour": classify_global_contour(voiced_f0),
                "final_contour": classify_final_contour(voiced_f0),
                "final_slope_hz_per_frame": safe_round(final_slope, 4),
                "pitch_peak_count": count_pitch_peaks(voiced_f0),
                "intonation_score_proxy": safe_round(intonation_score_proxy(voiced_f0), 4),
            }

        word_df = pd.DataFrame(word_rows)
        phone_df = pd.DataFrame(phone_rows)
        syll_df = pd.DataFrame(syll_rows)

        word_df.to_csv(WORD_REPORT_CSV, index=False)
        phone_df.to_csv(PHONE_REPORT_CSV, index=False)
        syll_df.to_csv(SYLL_REPORT_CSV, index=False)

        with open(INTON_JSON, "w", encoding="utf-8") as f:
            json.dump(inton, f, indent=2, ensure_ascii=False)

        report = {
            "audio_path": AUDIO_PATH,
            "transcript_original": RAW_TRANSCRIPT,
            "transcript_normalized_words": " ".join(ref_words_original),
            "transcript_alignment_text": alignment_text,
            "asr_hypothesis": hyp_text,
            "word_report_csv": WORD_REPORT_CSV,
            "phone_report_csv": PHONE_REPORT_CSV,
            "syllable_report_csv": SYLL_REPORT_CSV,
            "intonation_report_json": INTON_JSON,
            "sentence_stress_threshold": SENTENCE_STRESS_THRESHOLD,
            "summary": {
                "n_words": len(word_rows),
                "n_syllables": total_syllables,
                "speech_window_sec": safe_round(speech_window, 4),
                "pause_count": len(pauses),
                "total_pause_sec": safe_round(total_pause, 4),
                "mean_pause_sec": safe_round(mean_pause, 4),
                "speaking_rate_words_per_sec": safe_round(speaking_rate_wps, 4),
                "articulation_rate_syll_per_sec": safe_round(articulation_rate_sps, 4),
                "word_duration_cv": safe_round(word_duration_cv, 4),
                "syllable_nPVI": safe_round(syllable_nPVI, 4),
                "stress_interval_cv": safe_round(stress_interval_cv, 4),
                "flow_proxy_score": safe_round(flow_proxy_score, 4),
                "rhythm_proxy_score": safe_round(rhythm_proxy_score, 4),
                "overall_pronunciation_score_proxy": safe_round(overall_pron_proxy, 4),
                "top_sentence_stress_words": top_sentence_stress,
            },
            "intonation": inton,
            "words": word_df.to_dict(orient="records"),
            "syllables": syll_df.to_dict(orient="records"),
        }

        with open(JSON_REPORT, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        print("\\nSaved:")
        print(WORD_REPORT_CSV)
        print(PHONE_REPORT_CSV)
        print(SYLL_REPORT_CSV)
        print(INTON_JSON)
        print(JSON_REPORT)

        print("\\nTop-level summary:")
        print(json.dumps(report["summary"], indent=2))
        print("\\nDONE")
        return report

def analyze_audio(audio_path: str, transcript: str, out_dir: str, analyzer: PronunciationAnalyzer | None = None) -> dict:
    analyzer = analyzer or PronunciationAnalyzer()
    return analyzer.analyze(audio_path, transcript, out_dir)
