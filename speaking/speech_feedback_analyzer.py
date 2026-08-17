# ============================================================
# EMBEDDED SPEECH FEEDBACK ANALYZER
# Formerly: speech_feedback_analyzer.py
# ============================================================

#!/usr/bin/env python3
"""
speech_feedback_analyzer.py

Reads pronunciation/intonation report files and gives feedback on:
- flow / fluency
- intonation
- rhythm
- pauses and fillers
- word stress and pronunciation problems

Input can be:
1) a ZIP containing these files:
   - full_pronunciation_report.json
   - intonation_report.json
   - full_word_report.csv
   - full_syllable_report.csv
   - full_phone_report.csv

2) a folder containing those same files.

Example:
    python speech_feedback_analyzer.py reports.zip
    python speech_feedback_analyzer.py ./reports --out feedback.md
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd


FILLERS = {"uh", "um", "er", "erm", "ah", "hmm", "eh"}


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def pct(x: float | None) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "N/A"
    return f"{100 * x:.0f}%"


def label(score_0_to_1: float | None) -> str:
    if score_0_to_1 is None or math.isnan(score_0_to_1):
        return "unknown"
    if score_0_to_1 >= 0.80:
        return "strong"
    if score_0_to_1 >= 0.65:
        return "good"
    if score_0_to_1 >= 0.50:
        return "developing"
    if score_0_to_1 >= 0.35:
        return "needs work"
    return "weak"


def score_from_report(summary: Dict[str, Any], key: str) -> float | None:
    value = summary.get(key)
    if value is None:
        return None
    try:
        return clamp(float(value))
    except Exception:
        return None


def open_input(input_path: Path) -> Tuple[Path, tempfile.TemporaryDirectory | None]:
    """
    Returns a folder path containing the report files.
    If input_path is a ZIP, extracts it to a temporary folder.
    """
    if input_path.is_dir():
        return input_path, None

    if input_path.suffix.lower() == ".zip":
        tmp = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(input_path, "r") as z:
            z.extractall(tmp.name)
        return Path(tmp.name), tmp

    raise ValueError(f"Input must be a folder or .zip file: {input_path}")


def find_file(root: Path, name: str) -> Path:
    matches = list(root.rglob(name))
    if not matches:
        raise FileNotFoundError(f"Could not find {name} inside {root}")
    return matches[0]


def load_reports(input_path: str | Path) -> Dict[str, Any]:
    root, tmp = open_input(Path(input_path))
    data: Dict[str, Any] = {"_tmp": tmp, "_root": root}

    pronunciation_json = find_file(root, "full_pronunciation_report.json")
    with open(pronunciation_json, "r", encoding="utf-8") as f:
        data["pronunciation"] = json.load(f)

    intonation_json = find_file(root, "intonation_report.json")
    with open(intonation_json, "r", encoding="utf-8") as f:
        data["intonation"] = json.load(f)

    def safe_read_csv(path: Path, columns: list[str]) -> pd.DataFrame:
        try:
            return pd.read_csv(path)
        except pd.errors.EmptyDataError:
            return pd.DataFrame(columns=columns)

    data["words"] = safe_read_csv(
        find_file(root, "full_word_report.csv"),
        ["word_index", "word", "start", "end", "word_status", "pronunciation_score_proxy"],
    )
    data["syllables"] = safe_read_csv(
        find_file(root, "full_syllable_report.csv"),
        ["word_index", "word", "syllable_index", "start", "end", "duration"],
    )

    phone_path = None
    try:
        phone_path = find_file(root, "full_phone_report.csv")
    except FileNotFoundError:
        pass
    data["phones"] = (
        safe_read_csv(phone_path, ["word_index", "ref_word", "hyp_word", "phone_status"])
        if phone_path
        else pd.DataFrame()
    )

    return data


def add_pause_columns(words: pd.DataFrame) -> pd.DataFrame:
    words = words.copy()
    if "start" not in words.columns:
        words["start"] = pd.Series(dtype=float)
    if "end" not in words.columns:
        words["end"] = pd.Series(dtype=float)
    words["pause_after"] = pd.to_numeric(words["start"], errors="coerce").shift(-1) - pd.to_numeric(words["end"], errors="coerce")
    words.loc[words["pause_after"] < 0, "pause_after"] = 0
    return words


def fallback_flow_score(summary: Dict[str, Any], words: pd.DataFrame) -> float:
    """
    Computes a simple flow score if the report has no flow_proxy_score.
    The score rewards a moderate speaking rate, fewer long pauses, and fewer fillers.
    """
    wps = float(summary.get("speaking_rate_words_per_sec", 0) or 0)
    wpm = wps * 60
    speech_window = float(summary.get("speech_window_sec", 0) or 0)
    total_pause = float(summary.get("total_pause_sec", 0) or 0)

    pause_ratio = total_pause / speech_window if speech_window else 0.0
    filler_rate = 0.0
    if len(words) and "word" in words.columns:
        filler_rate = words["word"].astype(str).str.lower().isin(FILLERS).mean()

    # Ideal WPM for clear spoken English is roughly 120-170.
    if wpm <= 0:
        rate_score = 0.0
    elif 120 <= wpm <= 170:
        rate_score = 1.0
    elif wpm < 120:
        rate_score = clamp(wpm / 120)
    else:
        rate_score = clamp(1 - ((wpm - 170) / 80))

    pause_score = clamp(1 - (pause_ratio / 0.45))
    filler_score = clamp(1 - (filler_rate / 0.10))

    return clamp(0.45 * rate_score + 0.40 * pause_score + 0.15 * filler_score)


def fallback_rhythm_score(summary: Dict[str, Any]) -> float:
    """
    Computes a rough rhythm score if the report has no rhythm_proxy_score.
    Lower variation in stress intervals is generally smoother.
    nPVI varies by language/accent, so it is weighted lightly.
    """
    stress_cv = float(summary.get("stress_interval_cv", 1.0) or 1.0)
    npvi = float(summary.get("syllable_nPVI", 70.0) or 70.0)

    stress_score = clamp(1 - (stress_cv / 0.90))
    # Do not force nPVI to be too low; English naturally has rhythmic contrast.
    npvi_score = clamp(1 - (abs(npvi - 45) / 45))
    return clamp(0.70 * stress_score + 0.30 * npvi_score)


def analyze_flow(summary: Dict[str, Any], words: pd.DataFrame) -> Dict[str, Any]:
    words = add_pause_columns(words)
    flow_score = score_from_report(summary, "flow_proxy_score")
    if flow_score is None:
        flow_score = fallback_flow_score(summary, words)

    wps = float(summary.get("speaking_rate_words_per_sec", 0) or 0)
    wpm = wps * 60
    speech_window = float(summary.get("speech_window_sec", 0) or 0)
    total_pause = float(summary.get("total_pause_sec", 0) or 0)
    pause_ratio = total_pause / speech_window if speech_window else None

    if words.empty or speech_window <= 0:
        return {
            "score": None,
            "label": "unrateable",
            "wpm": 0.0,
            "speech_window_sec": speech_window,
            "total_pause_sec": total_pause,
            "pause_ratio": pause_ratio,
            "pause_count": 0,
            "mean_pause_sec": 0.0,
            "filler_count": 0,
            "long_pauses": [],
            "comments": ["No rateable speech was available for fluency analysis."],
        }

    if "word" in words.columns:
        fillers = words[words["word"].astype(str).str.lower().isin(FILLERS)].copy()
    else:
        fillers = pd.DataFrame()
    long_pauses = words[words["pause_after"].fillna(0) >= 0.50].copy()
    long_pauses = long_pauses.sort_values("pause_after", ascending=False)

    comments = []
    if wpm < 110:
        comments.append("Speaking rate is quite slow; try joining short phrases together.")
    elif wpm <= 150:
        comments.append("Speaking rate is clear and understandable.")
    elif wpm <= 180:
        comments.append("Speaking rate is natural, but check that stress and endings stay clear.")
    else:
        comments.append("Speaking rate is fast; slow slightly on important content words.")

    if pause_ratio is not None:
        if pause_ratio > 0.40:
            comments.append("Too much of the speech window is silence, so fluency sounds broken.")
        elif pause_ratio > 0.25:
            comments.append("Pausing is noticeable; reduce pauses inside phrases.")
        else:
            comments.append("Pause time is controlled.")

    if len(fillers) >= 4:
        comments.append("There are several filler sounds; replace them with short silent planning pauses.")
    elif len(fillers) > 0:
        comments.append("There are a few fillers; keep reducing them.")
    else:
        comments.append("No obvious filler words were found.")

    return {
        "score": flow_score,
        "label": label(flow_score),
        "wpm": wpm,
        "speech_window_sec": speech_window,
        "total_pause_sec": total_pause,
        "pause_ratio": pause_ratio,
        "pause_count": int(summary.get("pause_count", 0) or 0),
        "mean_pause_sec": float(summary.get("mean_pause_sec", 0) or 0),
        "filler_count": int(len(fillers)),
        "long_pauses": long_pauses[["word_index", "word", "pause_after"]].head(8).to_dict("records"),
        "comments": comments,
    }


def analyze_intonation(intonation: Dict[str, Any]) -> Dict[str, Any]:
    int_score = intonation.get("intonation_score_proxy")
    try:
        int_score = clamp(float(int_score))
    except Exception:
        int_score = None

    f0_std = float(intonation.get("f0_std_hz", 0) or 0)
    f0_range = float(intonation.get("f0_range_hz", 0) or 0)
    voiced_fraction = float(intonation.get("voiced_fraction", 0) or 0)
    final_contour = str(intonation.get("final_contour", "unknown"))
    global_contour = str(intonation.get("global_contour", "unknown"))

    comments = []
    if f0_std < 15:
        comments.append("Pitch movement is limited, which may sound flat.")
    elif f0_std < 30:
        comments.append("Pitch movement is present and mostly controlled.")
    else:
        comments.append("Pitch movement is varied; make sure it matches meaning, not hesitation.")

    if final_contour in {"final_rising", "rising"}:
        comments.append("Some final rises may sound unfinished unless you are asking a question.")
    elif final_contour in {"final_falling", "falling"}:
        comments.append("Final falling tones help statements sound complete.")
    elif final_contour == "final_level":
        comments.append("The ending is fairly level; use a clearer fall to sound more decisive.")
    else:
        comments.append("Final contour could not be interpreted clearly.")

    if voiced_fraction < 0.60:
        comments.append("There may be too much unvoiced/silent material for stable pitch tracking.")

    return {
        "score": int_score,
        "label": label(int_score),
        "f0_mean_hz": float(intonation.get("f0_mean_hz", 0) or 0),
        "f0_std_hz": f0_std,
        "f0_range_hz": f0_range,
        "voiced_fraction": voiced_fraction,
        "global_contour": global_contour,
        "final_contour": final_contour,
        "pitch_peak_count": int(intonation.get("pitch_peak_count", 0) or 0),
        "comments": comments,
    }


def _exclude_fillers(words: pd.DataFrame) -> pd.DataFrame:
    if words.empty or "word" not in words.columns:
        return words.copy()
    mask = ~words["word"].astype(str).str.lower().str.strip().isin(FILLERS)
    return words[mask].copy()


def analyze_rhythm(summary: Dict[str, Any], words: pd.DataFrame, syllables: pd.DataFrame) -> Dict[str, Any]:
    words_for_pronunciation = _exclude_fillers(words)
    if words_for_pronunciation.empty:
        return {
            "score": None,
            "label": "unrateable",
            "syllable_npvi": 0.0,
            "stress_interval_cv": 0.0,
            "articulation_rate_syll_per_sec": 0.0,
            "stress_error_count": 0,
            "stress_errors": [],
            "sentence_stressed_words": [],
            "comments": ["No rateable lexical speech was available for rhythm or stress analysis."],
        }
    rhythm_score = score_from_report(summary, "rhythm_proxy_score")
    if rhythm_score is None:
        rhythm_score = fallback_rhythm_score(summary)

    stress_errors = pd.DataFrame()
    if "word_stress_ok" in words_for_pronunciation.columns:
        stress_errors = words_for_pronunciation[words_for_pronunciation["word_stress_ok"] == 0].copy()

    sentence_stressed = pd.DataFrame()
    if "sentence_stress_binary" in words_for_pronunciation.columns:
        sentence_stressed = words_for_pronunciation[words_for_pronunciation["sentence_stress_binary"] == 1].copy()

    comments = []
    stress_cv = float(summary.get("stress_interval_cv", 0) or 0)
    npvi = float(summary.get("syllable_nPVI", 0) or 0)

    if stress_cv > 0.75:
        comments.append("Stress timing is irregular, so the rhythm may sound uneven.")
    elif stress_cv > 0.50:
        comments.append("Stress timing has some variation; aim for smoother phrase groups.")
    else:
        comments.append("Stress timing is fairly stable.")

    if len(stress_errors) >= 5:
        comments.append("Several multi-syllable words have misplaced primary stress.")
    elif len(stress_errors) > 0:
        comments.append("A few word-stress placements need correction.")
    else:
        comments.append("No major word-stress placement problems were found.")

    return {
        "score": rhythm_score,
        "label": label(rhythm_score),
        "syllable_npvi": npvi,
        "stress_interval_cv": stress_cv,
        "articulation_rate_syll_per_sec": float(summary.get("articulation_rate_syll_per_sec", 0) or 0),
        "stress_error_count": int(len(stress_errors)),
        "stress_errors": stress_errors[
            ["word_index", "word", "expected_primary_syllable", "observed_primary_syllable", "word_stress_score"]
        ].head(12).to_dict("records") if len(stress_errors) else [],
        "sentence_stressed_words": sentence_stressed[
            ["word_index", "word", "sentence_stress_score"]
        ].sort_values("sentence_stress_score", ascending=False).head(10).to_dict("records") if len(sentence_stressed) else [],
        "comments": comments,
    }


def analyze_pronunciation(words: pd.DataFrame) -> Dict[str, Any]:
    words = _exclude_fillers(words)
    if "pronunciation_score_proxy" not in words.columns:
        return {"overall": None, "problem_words": []}

    numeric_scores = pd.to_numeric(words["pronunciation_score_proxy"], errors="coerce")
    valid = numeric_scores.dropna()
    overall = float(valid.mean()) if len(valid) else None

    problem_words = words[numeric_scores.fillna(1) < 0.90].copy()
    if "pronunciation_score_proxy" in problem_words.columns:
        problem_words["pronunciation_score_proxy"] = pd.to_numeric(
            problem_words["pronunciation_score_proxy"], errors="coerce"
        )
    cols = [
        "word_index", "word", "hyp_word", "word_status", "pronunciation_score_proxy",
        "n_ref_phones", "n_ok_phones", "n_sub_phones", "n_del_phones", "n_ins_phones",
    ]
    cols = [c for c in cols if c in problem_words.columns]

    return {
        "overall": overall,
        "problem_words": problem_words[cols].sort_values("pronunciation_score_proxy").head(15).to_dict("records"),
    }


def format_records(records: List[Dict[str, Any]], fields: List[str]) -> str:
    if not records:
        return "- None found\n"

    lines = []
    for r in records:
        parts = []
        for f in fields:
            v = r.get(f)
            if isinstance(v, float):
                parts.append(f"{f}={v:.2f}")
            else:
                parts.append(f"{f}={v}")
        lines.append("- " + ", ".join(parts))
    return "\n".join(lines) + "\n"


def analyze_reports(input_path: str | Path) -> Dict[str, Any]:
    reports = load_reports(input_path)
    pron = reports["pronunciation"]
    summary = pron.get("summary", {})
    intonation = reports["intonation"]
    words = reports["words"]
    syllables = reports["syllables"]

    flow = analyze_flow(summary, words)
    into = analyze_intonation(intonation)
    rhythm = analyze_rhythm(summary, words, syllables)
    pron_feedback = analyze_pronunciation(words)
    overall_parts = [x["score"] for x in [flow, into, rhythm] if x.get("score") is not None]
    overall = sum(overall_parts) / len(overall_parts) if overall_parts else None
    return {
        "flow": flow,
        "intonation": into,
        "rhythm": rhythm,
        "pronunciation": pron_feedback,
        "overall_delivery_score": overall,
        "transcript": pron.get("transcript_original", ""),
        "asr_hypothesis": pron.get("asr_hypothesis", ""),
        "raw_summary": summary,
    }


def make_feedback(input_path: str | Path) -> str:
    analysis = analyze_reports(input_path)
    flow = analysis["flow"]
    into = analysis["intonation"]
    rhythm = analysis["rhythm"]
    pron_feedback = analysis["pronunciation"]
    overall = analysis["overall_delivery_score"]
    transcript = analysis["transcript"]
    asr_hyp = analysis["asr_hypothesis"]

    lines = []
    lines.append("# Speech feedback report\n")
    lines.append("## Overall\n")
    if overall is not None:
        lines.append(f"- Overall delivery score: {overall * 100:.0f}/100 ({label(overall)})")
    if flow.get("score") is not None:
        lines.append(f"- Flow / fluency: {flow['score'] * 100:.0f}/100 ({flow['label']})")
    else:
        lines.append("- Flow / fluency: score unavailable")
    if into.get("score") is not None:
        lines.append(f"- Intonation: {into['score'] * 100:.0f}/100 ({into['label']})")
    else:
        lines.append("- Intonation: score unavailable")
    if rhythm.get("score") is not None:
        lines.append(f"- Rhythm: {rhythm['score'] * 100:.0f}/100 ({rhythm['label']})")
    else:
        lines.append("- Rhythm: score unavailable")
    if pron_feedback["overall"] is not None:
        lines.append(f"- Pronunciation match: {pron_feedback['overall'] * 100:.0f}/100 ({label(pron_feedback['overall'])})")
    lines.append("")

    lines.append("## Flow / fluency\n")
    lines.append(f"- Speaking rate: {flow['wpm']:.0f} words per minute")
    lines.append(f"- Speech window: {flow['speech_window_sec']:.1f} sec")
    lines.append(f"- Total pause time: {flow['total_pause_sec']:.1f} sec ({pct(flow['pause_ratio'])} of the speech window)")
    lines.append(f"- Pause count: {flow['pause_count']}")
    lines.append(f"- Mean pause length: {flow['mean_pause_sec']:.2f} sec")
    lines.append(f"- Filler count: {flow['filler_count']}")
    for c in flow["comments"]:
        lines.append(f"- {c}")
    lines.append("\nLongest pauses:")
    lines.append(format_records(flow["long_pauses"], ["word_index", "word", "pause_after"]))

    lines.append("## Intonation\n")
    lines.append(f"- Mean pitch: {into['f0_mean_hz']:.1f} Hz")
    lines.append(f"- Pitch variation: {into['f0_std_hz']:.1f} Hz standard deviation")
    lines.append(f"- Pitch range: {into['f0_range_hz']:.1f} Hz")
    lines.append(f"- Voiced fraction: {pct(into['voiced_fraction'])}")
    lines.append(f"- Global contour: {into['global_contour']}")
    lines.append(f"- Final contour: {into['final_contour']}")
    lines.append(f"- Pitch peaks: {into['pitch_peak_count']}")
    for c in into["comments"]:
        lines.append(f"- {c}")
    lines.append("")

    lines.append("## Rhythm and stress\n")
    lines.append(f"- Articulation rate: {rhythm['articulation_rate_syll_per_sec']:.2f} syllables/sec")
    lines.append(f"- Syllable nPVI: {rhythm['syllable_npvi']:.1f}")
    lines.append(f"- Stress interval CV: {rhythm['stress_interval_cv']:.2f}")
    lines.append(f"- Word-stress errors: {rhythm['stress_error_count']}")
    for c in rhythm["comments"]:
        lines.append(f"- {c}")
    lines.append("\nWord-stress problems:")
    lines.append(format_records(
        rhythm["stress_errors"],
        ["word_index", "word", "expected_primary_syllable", "observed_primary_syllable", "word_stress_score"],
    ))

    lines.append("Most prominent sentence-stress words:")
    lines.append(format_records(
        rhythm["sentence_stressed_words"],
        ["word_index", "word", "sentence_stress_score"],
    ))

    lines.append("## Pronunciation problem words\n")
    lines.append(format_records(
        pron_feedback["problem_words"],
        ["word_index", "word", "hyp_word", "word_status", "pronunciation_score_proxy"],
    ))

    lines.append("## Practice advice\n")
    lines.append("- Mark your script with slashes at phrase boundaries, then speak one phrase per breath.")
    lines.append("- Keep silent pauses under about 0.5 seconds inside a sentence.")
    lines.append("- Replace filler sounds like 'uh' with a short silent pause.")
    lines.append("- For intonation, make statements finish with a clear fall, especially at the end of an answer.")
    lines.append("- Drill the listed word-stress problems slowly, then put them back into full sentences.")

    if transcript:
        lines.append("\n## Reference transcript\n")
        lines.append(transcript.strip())

    if asr_hyp:
        lines.append("\n## ASR hypothesis\n")
        lines.append(asr_hyp.strip())

    return "\n".join(lines).strip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Path to ZIP file or folder containing the reports")
    parser.add_argument("--out", default=None, help="Optional output Markdown file")
    args = parser.parse_args()

    feedback = make_feedback(args.input)

    if args.out:
        Path(args.out).write_text(feedback, encoding="utf-8")
        print(f"Wrote feedback to {args.out}")
    else:
        print(feedback)


