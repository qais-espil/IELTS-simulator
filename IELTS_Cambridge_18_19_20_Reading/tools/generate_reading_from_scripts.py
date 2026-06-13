"""Generate Cambridge 18/19/20 reading apps from extracted scripting JSON.

The scripting files are the source of truth for passages, question wording,
question type behavior, and source URLs. The Cambridge 16/17 reading apps are
used only as the Tkinter implementation reference.
"""

from __future__ import annotations

import json
import pprint
import re
from collections import Counter, defaultdict
from pathlib import Path


CHANGE_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = CHANGE_ROOT.parent
SCRIPTING_ROOT = CHANGE_ROOT / "scripting"
READING_ROOT = CHANGE_ROOT / "reading"
REFERENCE_FILE = (
    WORKSPACE_ROOT
    / "IELTS_Cambridge_17"
    / "reading"
    / "cambridge-ielts-17-academic-reading-test-4-fixed.py"
)

REFERENCE_LABEL = "IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py"

FOOTER_PREFIXES = (
    "Part 1:",
    "Part 2:",
    "Part 3:",
    "Submit",
    "Tip:",
    "Home",
    "Skyrocket",
    "Leave a Reply",
    "#",
    "Your Answer",
    "Correct Answer",
    "Our system is evaluating",
    "IELTS",
)


def clean_label(text: str) -> str:
    text = text.replace("â€“", "-").replace("–", "-").replace("â€¢", "-")
    return re.sub(r"\s+", " ", text).strip()


def split_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def is_footer(line: str) -> bool:
    return any(line.startswith(prefix) for prefix in FOOTER_PREFIXES)


def is_letter(line: str, max_letter: str = "H") -> bool:
    return bool(re.fullmatch(rf"[A-{max_letter}]\.?", line.strip()))


def normalize_letter(line: str) -> str:
    match = re.fullmatch(r"([A-H])\.?", line.strip())
    return match.group(1) if match else line.strip()


def question_range(raw: str) -> tuple[int, int]:
    match = re.search(r"Questions?\s+(\d+)\s*[-–]\s*(\d+)", raw, re.IGNORECASE)
    if not match:
        raise ValueError(f"Could not find question range in: {raw[:80]!r}")
    return int(match.group(1)), int(match.group(2))


def roman_value(value: str) -> int:
    values = {"i": 1, "v": 5, "x": 10}
    total = 0
    previous = 0
    for char in reversed(value.lower()):
        current = values[char]
        if current < previous:
            total -= current
        else:
            total += current
            previous = current
    return total


def title_excluded(line: str) -> bool:
    stripped = line.strip()
    return (
        not stripped
        or stripped.lower().startswith("questions ")
        or stripped in {"A", "B", "C", "D", "E", "F", "G", "H"}
        or re.fullmatch(r"[A-H]\.", stripped) is not None
        or stripped.isdigit()
        or stripped.lower() == "drop heading here"
        or stripped.startswith("*")
        or stripped.startswith("-")
        or stripped.startswith("—")
        or stripped.endswith(".")
        or len(stripped) < 3
    )


def starts_lower_not_by(line: str) -> bool:
    stripped = line.strip()
    return bool(stripped) and stripped[0].islower() and not stripped.lower().startswith("by ")


def passage_title_indices(lines: list[str]) -> list[int]:
    indices = [1]
    for index in range(2, len(lines) - 1):
        line = lines[index].strip()
        previous = lines[index - 1].strip()
        next_line = lines[index + 1].strip()
        if title_excluded(line) or len(line) > 105:
            continue
        if starts_lower_not_by(next_line):
            continue
        previous_boundary = (
            len(previous) > 110
            or previous.startswith("*")
            or previous.startswith("—")
            or re.search(r"[.!?][’\"”)]?$", previous) is not None
        )
        if previous_boundary:
            indices.append(index)

    deduped: list[int] = []
    for index in indices:
        if not deduped or index - deduped[-1] > 2:
            deduped.append(index)
    return deduped[:3]


def clean_passage_lines(lines: list[str]) -> list[str]:
    cleaned: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if line.isdigit() and index + 1 < len(lines) and lines[index + 1].strip().lower() == "drop heading here":
            index += 2
            continue
        cleaned.append(normalize_letter(line))
        index += 1
    return cleaned


def split_passages(data: dict) -> dict[int, dict[str, str]]:
    big_raw = max((block.get("raw", "") for block in data.get("question_blocks", [])), key=len)
    match = re.search(r"\nQuestions\s+1\s*[-–]", big_raw)
    passage_blob = big_raw[: match.start()] if match else big_raw
    lines = split_lines(passage_blob)
    if len(lines) < 4:
        return {
            1: {"title": "Part 1", "passage": ""},
            2: {"title": "Part 2", "passage": ""},
            3: {"title": "Part 3", "passage": ""},
        }

    starts = passage_title_indices(lines)
    if len(starts) < 3:
        raise ValueError(f"Could not split three passages for {data.get('title')}: {starts!r}")

    starts = starts[:3]
    ends = starts[1:] + [len(lines)]
    passages: dict[int, dict[str, str]] = {}
    for part, start, end in zip((1, 2, 3), starts, ends):
        segment = clean_passage_lines(lines[start:end])
        title = segment[0] if segment else f"Part {part}"
        passage = "\n".join(segment[1:]).strip()
        passages[part] = {"title": title, "passage": passage}
    return passages


def first_question_index(lines: list[str], start_q: int) -> int:
    target = str(start_q)
    for index, line in enumerate(lines):
        if line == target:
            return index
    return -1


def segment_for_question(lines: list[str], qnum: int, end_q: int, start_index: int = 0) -> list[str]:
    target = str(qnum)
    index = -1
    for candidate in range(start_index, len(lines)):
        if lines[candidate] == target:
            index = candidate
            break
    if index < 0:
        return []

    collected: list[str] = []
    next_numbers = {str(value) for value in range(qnum + 1, end_q + 1)}
    for line in lines[index + 1 :]:
        if line in next_numbers or is_footer(line):
            break
        collected.append(line)
    return collected


def truncate_at_options(lines: list[str]) -> list[str]:
    output: list[str] = []
    for line in lines:
        if line == "A" or line == "A.":
            break
        output.append(line)
    return output


def text_from_lines(lines: list[str]) -> str:
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def choices_from_range(raw: str, fallback: list[str] | None = None) -> list[str]:
    match = re.search(r"A\s*[-–]\s*([A-H])", raw)
    if match:
        end = match.group(1)
        return [chr(code) for code in range(ord("A"), ord(end) + 1)]
    if fallback:
        return list(fallback)
    return ["A", "B", "C", "D"]


def option_pairs(lines: list[str], choices: list[str]) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    seen: set[str] = set()
    choice_set = set(choices)
    index = 0
    while index < len(lines):
        line = normalize_letter(lines[index])
        if line in choice_set and line not in seen and index + 1 < len(lines):
            next_line = lines[index + 1].strip()
            if next_line and not is_letter(next_line, choices[-1]) and not next_line.isdigit():
                pairs.append((line, next_line))
                seen.add(line)
                index += 2
                continue
        dotted = re.match(r"^([A-H])\.\s*(.+)$", lines[index].strip())
        if dotted and dotted.group(1) in choice_set and dotted.group(1) not in seen:
            pairs.append((dotted.group(1), dotted.group(2).strip()))
            seen.add(dotted.group(1))
        index += 1
    return pairs


def roman_heading_options(raw: str) -> list[tuple[str, str]]:
    lines = split_lines(raw)
    options: dict[str, str] = {}
    index = 0
    while index < len(lines):
        line = lines[index]
        inline = re.match(r"^(i{1,3}|iv|v|vi{0,3}|ix|x)\.\s+(.+)$", line, re.IGNORECASE)
        separate = re.match(r"^(i{1,3}|iv|v|vi{0,3}|ix|x)\.$", line, re.IGNORECASE)
        if inline:
            value = inline.group(1).lower()
            options.setdefault(value, inline.group(2).strip())
        elif separate and index + 1 < len(lines):
            value = separate.group(1).lower()
            options.setdefault(value, lines[index + 1].strip())
            index += 1
        index += 1
    return sorted(options.items(), key=lambda item: roman_value(item[0]))


def radio_options(raw: str) -> list[str]:
    upper = raw.upper()
    if "YES" in upper and "\nNO\n" in upper:
        return ["YES", "NO", "NOT GIVEN"]
    return ["TRUE", "FALSE", "NOT GIVEN"]


def parse_radio(raw: str, start_q: int, end_q: int) -> dict:
    lines = split_lines(raw)
    questions = {}
    for qnum in range(start_q, end_q + 1):
        segment = truncate_at_options(segment_for_question(lines, qnum, end_q))
        questions[qnum] = text_from_lines(segment) or f"Question {qnum}"
    return {
        "type": "radio",
        "options": radio_options(raw),
        "intro": intro_before_first_question(raw, start_q),
        "questions": questions,
    }


def parse_mcq(raw: str, start_q: int, end_q: int) -> dict:
    lines = split_lines(raw)
    questions = {}
    for qnum in range(start_q, end_q + 1):
        segment = segment_for_question(lines, qnum, end_q)
        prompt_lines: list[str] = []
        options: list[str] = []
        index = 0
        while index < len(segment):
            if normalize_letter(segment[index]) == "A":
                break
            prompt_lines.append(segment[index])
            index += 1
        while index < len(segment):
            letter = normalize_letter(segment[index])
            if letter in {"A", "B", "C", "D"}:
                option_parts: list[str] = []
                index += 1
                while index < len(segment) and normalize_letter(segment[index]) not in {"A", "B", "C", "D"}:
                    option_parts.append(segment[index])
                    index += 1
                options.append(text_from_lines(option_parts))
                continue
            index += 1
        questions[qnum] = {
            "prompt": text_from_lines(prompt_lines) or f"Question {qnum}",
            "options": options or ["A", "B", "C", "D"],
        }
    return {"type": "mcq", "questions": questions}


def intro_before_first_question(raw: str, start_q: int) -> str:
    lines = split_lines(raw)
    first = first_question_index(lines, start_q)
    if first < 0:
        return text_from_lines(lines[:8])
    return "\n".join(lines[:first]).strip()


def parse_combo(raw: str, start_q: int, end_q: int, fallback_choices: list[str] | None = None) -> dict:
    lines = split_lines(raw)
    choices = choices_from_range(raw, fallback_choices)
    first = first_question_index(lines, start_q)
    prefix_lines = lines[:first] if first >= 0 else lines
    pairs = option_pairs(prefix_lines, choices)
    intro_lines = prefix_lines[:]
    if pairs:
        intro_lines = [line for line in intro_lines if not is_letter(line, choices[-1])]
        intro_lines.append("List")
        intro_lines.extend(f"{letter}  {label}" for letter, label in pairs)

    questions = {}
    for qnum in range(start_q, end_q + 1):
        questions[qnum] = text_from_lines(segment_for_question(lines, qnum, end_q, first if first >= 0 else 0)) or f"Question {qnum}"

    return {
        "type": "combo",
        "choices": choices,
        "intro": "\n".join(intro_lines).strip(),
        "questions": questions,
    }


def parse_choose_two(raw: str, start_q: int, end_q: int, fallback_choices: list[str] | None = None) -> dict:
    lines = split_lines(raw)
    choices = choices_from_range(raw, fallback_choices)
    pairs = option_pairs(lines, choices)
    first_option = next((index for index, line in enumerate(lines) if normalize_letter(line) in set(choices)), -1)
    prompt_lines = []
    if first_option >= 0:
        prompt_lines = [line for line in lines[:first_option] if not line.isdigit() and not line.lower().startswith("questions")]
    prompt = text_from_lines(prompt_lines[-3:]) or "Choose TWO letters."
    intro_lines = [prompt] + [f"{letter}  {label}" for letter, label in pairs]
    return {
        "type": "choose_two",
        "choices": choices,
        "intro": "\n".join(intro_lines),
        "questions": {start_q: "First letter", end_q: "Second letter"},
    }


def parse_heading_drag_drop(raw: str, start_q: int, end_q: int) -> dict:
    options = roman_heading_options(raw)
    intro = raw.split("List of Headings", 1)[0].strip()
    letters = [chr(code) for code in range(ord("A"), ord("A") + (end_q - start_q + 1))]
    return {
        "type": "heading_drag_drop",
        "intro": intro,
        "heading_options": options,
        "questions": {qnum: f"Paragraph {letter}" for qnum, letter in zip(range(start_q, end_q + 1), letters)},
    }


def parse_entry(raw: str, start_q: int, end_q: int) -> dict:
    lines = split_lines(raw)
    intro = intro_before_first_question(raw, start_q)
    marker_text = lines_to_marker_text(lines, range(start_q, end_q + 1), drop_answer=False)
    questions = {}
    for qnum in range(start_q, end_q + 1):
        questions[qnum] = marker_prompt(marker_text, qnum)
    return {"type": "entry", "intro": intro, "questions": questions}


def lines_to_marker_text(lines: list[str], qnums: range, drop_answer: bool) -> str:
    qset = {str(qnum) for qnum in qnums}
    output: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if is_footer(line):
            break
        if line in qset:
            output.append(f"__Q{line}__")
            if drop_answer and index + 1 < len(lines) and lines[index + 1].lower() == "drop answer here":
                index += 1
        else:
            output.append(line)
        index += 1
    return re.sub(r"\s+", " ", " ".join(output)).strip()


def marker_prompt(text: str, qnum: int) -> str:
    marker = f"__Q{qnum}__"
    position = text.find(marker)
    if position < 0:
        return f"Answer for question {qnum}"
    previous_marker = text.rfind("__Q", 0, position)
    next_marker = text.find("__Q", position + len(marker))
    start = previous_marker + 6 if previous_marker >= 0 else max(0, position - 140)
    end = next_marker if next_marker >= 0 else min(len(text), position + len(marker) + 160)
    before = text[start:position].strip()
    after = text[position + len(marker) : end].strip()
    before = re.sub(r"^Questions?\s+\d+\s*[-–]\s*\d+\s*", "", before).strip()
    prompt = f"{before} ____ {after}".strip()
    prompt = re.sub(r"\s+", " ", prompt)
    return prompt or f"Answer for question {qnum}"


def parse_summary_drag_drop(raw: str, start_q: int, end_q: int) -> dict:
    lines = split_lines(raw)
    option_start = next((index for index, line in enumerate(lines) if line.lower().startswith("drag and drop")), len(lines))
    body_lines = lines[:option_start]
    option_lines = lines[option_start + 1 :] if option_start < len(lines) else []
    choices = choices_from_range(raw)
    word_options = option_pairs(option_lines, choices)
    if not word_options:
        word_options = option_pairs(lines, choices)

    first = first_question_index(body_lines, start_q)
    pre_question = body_lines[:first] if first >= 0 else body_lines[:8]
    summary_title = ""
    for line in reversed(pre_question):
        lower = line.lower()
        if line.isdigit() or lower.startswith("questions") or "answer sheet" in lower or "choose" in lower or "complete" in lower or "below" in lower:
            continue
        if len(line) <= 90:
            summary_title = line
            break

    marker_text = lines_to_marker_text(body_lines, range(start_q, end_q + 1), drop_answer=True)
    items = []
    for qnum in range(start_q, end_q + 1):
        marker = f"__Q{qnum}__"
        position = marker_text.find(marker)
        if position < 0:
            items.append((qnum, f"Question {qnum}", "."))
            continue
        previous_marker = marker_text.rfind("__Q", 0, position)
        next_marker = marker_text.find("__Q", position + len(marker))
        start = previous_marker + 6 if previous_marker >= 0 else 0
        end = next_marker if next_marker >= 0 else len(marker_text)
        before = marker_text[start:position].strip()
        after = marker_text[position + len(marker) : end].strip()
        before = re.sub(r"^Questions?\s+\d+\s*[-–]\s*\d+\s*", "", before).strip()
        items.append((qnum, before, after))

    return {
        "type": "summary_drag_drop",
        "intro": intro_before_first_question(raw, start_q),
        "summary_title": summary_title,
        "word_options": word_options,
        "summary_items": items,
        "questions": {qnum: f"Answer for question {qnum}" for qnum in range(start_q, end_q + 1)},
    }


def classify_section(raw: str, scraped_type: str) -> str:
    lower = raw.lower()
    if raw.startswith("questions "):
        return "skip"
    if re.search(r"choose\s+two\s+letters?", lower):
        return "choose_two"
    if "list of headings" in lower or "choose the correct heading" in lower:
        return "heading_drag_drop"
    if "drop answer here" in lower or "drag and drop an option" in lower:
        return "summary_drag_drop"
    if scraped_type == "radio" or ("not given" in lower and ("true" in lower or "yes" in lower)):
        return "radio"
    if scraped_type == "mcq" or "choose the correct letter" in lower:
        return "mcq"
    if (
        "which paragraph contains" in lower
        or "which section contains" in lower
        or "match each" in lower
        or "match the statements" in lower
        or "list of people" in lower
        or "list of timber" in lower
    ):
        return "combo"
    return "entry"


def parse_section(section: dict) -> dict | None:
    raw = section.get("raw", "")
    scraped_type = section.get("type", "")
    kind = classify_section(raw, scraped_type)
    if kind == "skip":
        return None
    start_q, end_q = question_range(raw)
    fallback_choices = section.get("choices") or None
    label_kind = {
        "radio": "True False Not Given" if radio_options(raw)[0] == "TRUE" else "Yes No Not Given",
        "mcq": "MCQ",
        "combo": "Matching",
        "choose_two": "Choose Two",
        "heading_drag_drop": "Matching Headings",
        "summary_drag_drop": "Summary Drag Drop",
        "entry": "Completion",
    }[kind]
    parsed = {
        "label": f"Questions {start_q}-{end_q} - {label_kind}",
        "raw_type": clean_label(section.get("label", "")),
        "source_type": kind,
    }
    if kind == "radio":
        parsed.update(parse_radio(raw, start_q, end_q))
    elif kind == "mcq":
        parsed.update(parse_mcq(raw, start_q, end_q))
    elif kind == "combo":
        parsed.update(parse_combo(raw, start_q, end_q, fallback_choices))
    elif kind == "choose_two":
        parsed.update(parse_choose_two(raw, start_q, end_q, fallback_choices))
    elif kind == "heading_drag_drop":
        parsed.update(parse_heading_drag_drop(raw, start_q, end_q))
    elif kind == "summary_drag_drop":
        parsed.update(parse_summary_drag_drop(raw, start_q, end_q))
    else:
        parsed.update(parse_entry(raw, start_q, end_q))
    return parsed


def build_test_data(data: dict) -> tuple[dict, list[tuple[int, int]], list[dict]]:
    passages = split_passages(data)
    test_data = {}
    orderless_groups: list[tuple[int, int]] = []
    mapping_rows: list[dict] = []

    for part in (1, 2, 3):
        qrange = (1, 13) if part == 1 else (14, 26) if part == 2 else (27, 40)
        parsed_sections = []
        raw_sections = data.get("parts", {}).get(str(part), {}).get("sections", [])
        for section in raw_sections:
            parsed = parse_section(section)
            if parsed is None:
                continue
            source_type = parsed.pop("source_type")
            raw_type = parsed.pop("raw_type")
            parsed_sections.append(parsed)
            numbers = sorted(parsed.get("questions", {}).keys())
            if parsed["type"] == "choose_two" and len(numbers) == 2:
                orderless_groups.append((numbers[0], numbers[1]))
            mapping_rows.append(
                {
                    "part": part,
                    "questions": f"{numbers[0]}-{numbers[-1]}" if numbers else "",
                    "script_label": raw_type,
                    "generated_type": parsed["type"],
                    "detected_type": source_type,
                    "reference": REFERENCE_LABEL,
                }
            )

        test_data[part] = {
            "title": passages[part]["title"],
            "passage": passages[part]["passage"],
            "qrange": qrange,
            "sections": parsed_sections,
        }
    return test_data, orderless_groups, mapping_rows


def file_slug(path: Path) -> tuple[str, str]:
    match = re.search(r"cambridge-ielts-(\d+)-academic-reading-test-(\d+)", path.name)
    if not match:
        raise ValueError(f"Could not parse test number from {path}")
    return match.group(1), match.group(2)


def generated_filename(cambridge: str, test: str) -> str:
    return f"cambridge-ielts-{cambridge}-academic-reading-test-{test}-generated.py"


def renderer_suffix(title: str) -> str:
    reference = REFERENCE_FILE.read_text(encoding="utf-8", errors="replace")
    suffix = reference[reference.index("class IELTSReadingApp") :]
    suffix = suffix.replace("IELTS Reading - Cambridge IELTS 17 Academic Reading Test 4", f"IELTS Reading - {title}")
    suffix = suffix.replace("Cambridge IELTS 17 Academic Reading Test 4", title)
    return suffix


def code_for(title: str, source_rel: str, test_data: dict, orderless_groups: list[tuple[int, int]]) -> str:
    constants = """PRIMARY_BG = "#ffffff"
PANEL_BG = "#f7f7f9"
BAR_BG = "#fafafa"
BTN_BG = "#eeeeee"
HOVER_BG = "#dbeafe"
DANGER = "#dc2626"
NOTE_YELLOW = "#fff9c4"
HL_YELLOW = "#fff59d"
ACTIVE_BLUE = "#2563eb"
EMPTY_BLACK = "#111111"
ANSWERED_WHITE = "#ffffff"
"""
    orderless_repr = pprint.pformat([([a, b], []) for a, b in orderless_groups], width=100, sort_dicts=False)
    test_data_repr = pprint.pformat(test_data, width=105, sort_dicts=False)
    return (
        "# -*- coding: utf-8 -*-\n"
        "import re\n"
        "import tkinter as tk\n"
        "from tkinter import ttk, messagebox\n\n"
        "# ------------------------------------------------------------\n"
        f"# IELTS Reading Simulation - {title}\n"
        "# ------------------------------------------------------------\n"
        f"# Generated from scripting source: {source_rel}\n"
        f"# Renderer reference: {REFERENCE_LABEL}\n"
        "# Correct answers were not plainly available in the scripting files,\n"
        "# so submit follows the reference fallback and counts answered questions.\n"
        "# ------------------------------------------------------------\n\n"
        f"{constants}\n"
        "ANSWER_KEY = {}\n"
        f"ORDERLESS_GROUPS = {orderless_repr}\n\n"
        f"TEST_DATA = {test_data_repr}\n\n\n"
        f"{renderer_suffix(title)}"
    )


def write_mapping_doc(rows_by_test: dict[str, list[dict]], source_urls: dict[str, dict]) -> None:
    lines = [
        "# Cambridge 18/19/20 Reading Generation Map",
        "",
        "Scripting JSON/TXT files are the source of truth for passages, question wording, source URLs, and question behavior.",
        f"The Tkinter renderer and interaction patterns are taken from `{REFERENCE_LABEL}`.",
        "",
        "Correct answers were not plainly available in the provided static scripting files, so generated apps keep `ANSWER_KEY = {}` and use the existing submit fallback that counts answered questions.",
        "",
        "## Question-Type Reference Mapping",
        "",
        "| Script pattern | Generated type | Reference behavior |",
        "| --- | --- | --- |",
        "| TRUE/FALSE/NOT GIVEN or YES/NO/NOT GIVEN | `radio` | Radio-button statement blocks |",
        "| Choose the correct letter A-D | `mcq` | One radio group per MCQ |",
        "| Match each / Which paragraph contains / Which section contains | `combo` | Matching table with letter choices |",
        "| Choose TWO letters | `choose_two` | Checkbox block capped at two selected letters |",
        "| Choose the correct heading / List of Headings | `heading_drag_drop` | Drag headings onto passage drop zones |",
        "| Drop answer here / list of phrases or sentence endings | `summary_drag_drop` | Drag options into summary blanks |",
        "| Sentence, notes, table, and summary completion without option list | `entry` | Inline text-entry blanks |",
        "",
        "## Generated Files",
        "",
    ]
    for key in sorted(rows_by_test):
        info = source_urls[key]
        lines.extend(
            [
                f"### {info['title']}",
                "",
                f"- Source URL: {info['url']}",
                f"- Scripting source: `{info['source']}`",
                f"- Generated code: `{info['code']}`",
                "",
                "| Part | Questions | Script label | Generated type | Reference implementation | Deviations |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in rows_by_test[key]:
            deviation = "None beyond missing answer key fallback."
            if row["generated_type"] in {"summary_drag_drop", "heading_drag_drop"}:
                deviation = "Passage/script markers were normalized so the existing drag/drop widgets can render them."
            lines.append(
                f"| {row['part']} | {row['questions']} | {row['script_label']} | `{row['generated_type']}` | `{row['reference']}` | {deviation} |"
            )
        lines.append("")
    (CHANGE_ROOT / "QUESTION_TYPE_MAPPING.md").write_text("\n".join(lines), encoding="utf-8")


def write_readme(generated_count: int) -> None:
    text = f"""# IELTS Cambridge 18/19/20 Reading

This folder contains the isolated changes generated from the three supplied RAR archives.

- `scripting/18`, `scripting/19`, and `scripting/20` contain the extracted scripting JSON/TXT source files.
- `reading/18`, `reading/19`, and `reading/20` contain the generated Tkinter reading apps.
- `source_urls.json` records the source URL for each generated app.
- `QUESTION_TYPE_MAPPING.md` explains how every generated question block maps back to the Cambridge 16/17 reference implementation.

Generated apps: {generated_count}

The provided scripts did not include static answer keys, so the generated apps collect responses and count answered questions on submit. Add an `ANSWER_KEY` later if scoring data becomes available.
"""
    (CHANGE_ROOT / "README.md").write_text(text, encoding="utf-8")


def main() -> None:
    grouped_json_files: dict[tuple[str, str], list[Path]] = defaultdict(list)
    for path in sorted(SCRIPTING_ROOT.glob("*/*.json")):
        cambridge, test = file_slug(path)
        grouped_json_files[(cambridge, test)].append(path)

    json_files = [
        sorted(paths, key=lambda candidate: ("(" in candidate.name, candidate.name))[0]
        for _key, paths in sorted(grouped_json_files.items())
    ]

    rows_by_test: dict[str, list[dict]] = {}
    source_urls: dict[str, dict] = {}
    type_counter: Counter[str] = Counter()
    generated = 0

    for path in json_files:
        cambridge, test = file_slug(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        test_data, orderless_groups, mapping_rows = build_test_data(data)
        for row in mapping_rows:
            type_counter[row["generated_type"]] += 1

        output_dir = READING_ROOT / cambridge
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / generated_filename(cambridge, test)
        source_rel = path.relative_to(CHANGE_ROOT).as_posix()
        output_file.write_text(
            code_for(data["title"], source_rel, test_data, orderless_groups),
            encoding="utf-8",
        )

        key = f"{cambridge}-{test}"
        rows_by_test[key] = mapping_rows
        source_urls[key] = {
            "title": data["title"],
            "url": data.get("url"),
            "source": source_rel,
            "code": output_file.relative_to(CHANGE_ROOT).as_posix(),
            "answer_key_available": bool(data.get("answers")),
        }
        generated += 1

    (CHANGE_ROOT / "source_urls.json").write_text(
        json.dumps(source_urls, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_mapping_doc(rows_by_test, source_urls)
    write_readme(generated)
    print(f"Generated {generated} reading apps.")
    print("Question type counts:")
    for kind, count in sorted(type_counter.items()):
        print(f"  {kind}: {count}")


if __name__ == "__main__":
    main()
