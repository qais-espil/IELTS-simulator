# Cambridge 18/19/20 Reading Generation Map

Scripting JSON/TXT files are the source of truth for passages, question wording, source URLs, and question behavior.
The Tkinter renderer and interaction patterns are taken from `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py`.

Correct answers were not plainly available in the provided static scripting files, so generated apps keep `ANSWER_KEY = {}` and use the existing submit fallback that counts answered questions.

## Question-Type Reference Mapping

| Script pattern | Generated type | Reference behavior |
| --- | --- | --- |
| TRUE/FALSE/NOT GIVEN or YES/NO/NOT GIVEN | `radio` | Radio-button statement blocks |
| Choose the correct letter A-D | `mcq` | One radio group per MCQ |
| Match each / Which paragraph contains / Which section contains | `combo` | Matching table with letter choices |
| Choose TWO letters | `choose_two` | Checkbox block capped at two selected letters |
| Choose the correct heading / List of Headings | `heading_drag_drop` | Drag headings onto passage drop zones |
| Drop answer here / list of phrases or sentence endings | `summary_drag_drop` | Drag options into summary blanks |
| Sentence, notes, table, and summary completion without option list | `entry` | Inline text-entry blanks |

## Generated Files

### Cambridge IELTS 18 Academic Reading Test 1

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-18-academic-reading-test-1/
- Scripting source: `scripting/18/cambridge-ielts-18-academic-reading-test-1.json`
- Generated code: `reading/18/cambridge-ielts-18-academic-reading-test-1-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-3 | Questions 1-3 • Unknown | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 4-7 | Questions 4-7 • Table Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 8-13 | Questions 8-13 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-18 | Questions 14-18 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 19-21 | Questions 19-21 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 22-26 | Questions 22-26 • Unknown | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-31 | Questions 27-31 • Matching Paragraphs | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 32-35 | Questions 32-35 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 36-40 | Questions 36-40 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 18 Academic Reading Test 2

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-18-academic-reading-test-2/
- Scripting source: `scripting/18/cambridge-ielts-18-academic-reading-test-2.json`
- Generated code: `reading/18/cambridge-ielts-18-academic-reading-test-2-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-8 | Questions 1-8 • Notes Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 9-13 | Questions 9-13 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-19 | Questions 14-19 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 20-23 | Questions 20-23 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 24-26 | Questions 24-26 • Unknown | `summary_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 3 | 27-33 | Questions 27-33 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 34-40 | Questions 34-40 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 18 Academic Reading Test 3

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-18-academic-reading-test-3/
- Scripting source: `scripting/18/cambridge-ielts-18-academic-reading-test-3.json`
- Generated code: `reading/18/cambridge-ielts-18-academic-reading-test-3-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-4 | Questions 1-4 • Matching Paragraphs | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 5-8 | Questions 5-8 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 9-13 | Questions 9-13 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-20 | Questions 14-20 • Unknown | `heading_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 2 | 21-23 | Questions 21-23 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 24-26 | Questions 24-26 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-30 | Questions 27-30 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 31-35 | Questions 31-35 • Unknown | `summary_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 3 | 36-40 | Questions 36-40 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 18 Academic Reading Test 4

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-18-academic-reading-test-4/
- Scripting source: `scripting/18/cambridge-ielts-18-academic-reading-test-4.json`
- Generated code: `reading/18/cambridge-ielts-18-academic-reading-test-4-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-5 | Questions 1-5 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 6-9 | Questions 6-9 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 10-11 | Questions 10-11 • Choose Two | `choose_two` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 12-13 | Questions 12-13 • Choose Two | `choose_two` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-16 | Questions 14-16 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 17-22 | Questions 17-22 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 23-26 | Questions 23-26 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-30 | Questions 27-30 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 31-36 | Questions 31-36 • Unknown | `summary_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 3 | 37-40 | Questions 37-40 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 19 Academic Reading Test 4

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-19-academic-reading-test-4/
- Scripting source: `scripting/19/cambridge-ielts-19-academic-reading-test-4.json`
- Generated code: `reading/19/cambridge-ielts-19-academic-reading-test-4-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-6 | Questions 1-6 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 7-13 | Questions 7-13 • Notes Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-17 | Questions 14-17 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 18-23 | Questions 18-23 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 24-26 | Questions 24-26 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-30 | Questions 27-30 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 31-35 | Questions 31-35 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 36-40 | Questions 36-40 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 20 Academic Reading Test 1

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-20-academic-reading-test-1/
- Scripting source: `scripting/20/cambridge-ielts-20-academic-reading-test-1.json`
- Generated code: `reading/20/cambridge-ielts-20-academic-reading-test-1-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-6 | Questions 1-6 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 7-13 | Questions 7-13 • Notes Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-18 | Questions 14-18 • Matching Paragraphs | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 19-23 | Questions 19-23 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 24-26 | Questions 24-26 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-30 | Questions 27-30 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 31-35 | Questions 31-35 • Unknown | `summary_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 3 | 36-40 | Questions 36-40 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 20 Academic Reading Test 2

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-20-academic-reading-test-2/
- Scripting source: `scripting/20/cambridge-ielts-20-academic-reading-test-2.json`
- Generated code: `reading/20/cambridge-ielts-20-academic-reading-test-2-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-6 | Questions 1-6 • Notes Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 7-13 | Questions 7-13 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-16 | Questions 14-16 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 17-22 | Questions 17-22 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 23-24 | Questions 23-24 • Choose Two | `choose_two` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 25-26 | Questions 25-26 • Choose Two | `choose_two` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-32 | Questions 27-32 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 33-37 | Questions 33-37 • Unknown | `summary_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 3 | 38-40 | Questions 38-40 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 20 Academic Reading Test 3

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-20-academic-reading-test-3/
- Scripting source: `scripting/20/cambridge-ielts-20-academic-reading-test-3.json`
- Generated code: `reading/20/cambridge-ielts-20-academic-reading-test-3-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-7 | Questions 1-7 • Notes Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 8-13 | Questions 8-13 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-19 | Questions 14-19 • Unknown | `heading_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 2 | 20-21 | Questions 20-21 • Choose Two | `choose_two` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 22-23 | Questions 22-23 • Choose Two | `choose_two` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 24-26 | Questions 24-26 • Unknown | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-33 | Questions 27-33 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 34-36 | Questions 34-36 • Unknown | `summary_drag_drop` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | Passage/script markers were normalized so the existing drag/drop widgets can render them. |
| 3 | 37-40 | Questions 37-40 • Mcq | `mcq` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |

### Cambridge IELTS 20 Academic Reading Test 4

- Source URL: https://engnovate.com/ielts-reading-tests/cambridge-ielts-20-academic-reading-test-4/
- Scripting source: `scripting/20/cambridge-ielts-20-academic-reading-test-4.json`
- Generated code: `reading/20/cambridge-ielts-20-academic-reading-test-4-generated.py`

| Part | Questions | Script label | Generated type | Reference implementation | Deviations |
| --- | --- | --- | --- | --- | --- |
| 1 | 1-7 | Questions 1-7 • Notes Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 1 | 8-13 | Questions 8-13 • True False Not Given | `radio` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 14-17 | Questions 14-17 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 18-22 | Questions 18-22 • Unknown | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 2 | 23-26 | Questions 23-26 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 27-31 | Questions 27-31 • Unknown | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 32-36 | Questions 32-36 • Matching List | `combo` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
| 3 | 37-40 | Questions 37-40 • Summary Completion | `entry` | `IELTS_Cambridge_17/reading/cambridge-ielts-17-academic-reading-test-4-fixed.py` | None beyond missing answer key fallback. |
