from __future__ import annotations

import json

FEW_SHOT_PART1_CONTENT = '\nExample Examiner Feedback (Content & Delivery – Part 1)\n--------------------------------------------------------\n- Brevity: Responses are short and direct, around 2–4 sentences each. ✅\n- Personalization: Answers contain personal opinions and experiences. ✅\n- Naturalness: Speech sounds conversational and relaxed, not memorized. ✅\n- Relevance: All answers address the question directly without digression. ✅\n\nExample:\nQ: Do you prefer spending time alone or with friends?\nA: I usually prefer spending time with my friends because I’m quite sociable.\nWe often go out for dinner or just hang out and talk. But sometimes, I do enjoy\nbeing alone when I need to recharge. → Excellent balance of personal detail and clarity.\n'

FEW_SHOT_PART1_LANGUAGE = '\nExample Examiner Feedback (Language – Part 1)\n----------------------------------------------\nFluency & Coherence:\n- Speaks smoothly with natural pauses; no long hesitation. ✅\n- Connects ideas well with linking words such as “because”, “so”, and “but”.\n\nLexical Resource:\n- Vocabulary is appropriate and varied (“recharge”, “hang out”, “sociable”). ✅\n- Some informal expressions are fine in Part 1.\n\nGrammar:\n- Minor tense inconsistencies (“I usually prefer” vs. “I am prefer”) noted. ⚠️\n- Sentences are generally well‑structured.\n\nSuggestions for Improvement:\n- Practise expanding each idea slightly while keeping fluency.\n- Review verb tense consistency for habitual vs. current activities.\n'

FEW_SHOT_PART2_CONTENT = '\nExample Examiner Feedback (Content – Part 2)\n---------------------------------------------\n- Sub‑question Coverage: All cue points addressed clearly. ✅\n- Personalization: Response is fully personal and on‑topic. ✅\n- Organization: Introduction, development, and conclusion are evident. ✅\n\nExample:\nQ: Describe a time when you had to make a difficult decision.\nA: I once had to decide whether to move abroad for a job. It was difficult because\nI had to leave my family behind. I talked to them and finally decided to go,\nand it turned out to be a great experience. → Excellent structure covering all prompts.\n'

FEW_SHOT_PART2_LANGUAGE = '\nExample Examiner Feedback (Language – Part 2)\n----------------------------------------------\nFluency & Coherence:\n- Maintains a continuous flow for 1–2 minutes with minimal hesitation. ✅\n- Uses connectors like “because”, “however”, “in the end”. ✅\n\nLexical Resource:\n- Wide range of topic‑related vocabulary (“opportunity”, “abroad”, “challenging”). ✅\n- Occasional repetition of common verbs (“decide”) – could diversify.\n\nGrammar:\n- Mostly accurate. Some slips with articles (“a job abroad” vs. “job abroad”). ⚠️\n- Good use of complex sentences (“although it was hard, I decided to try”). ✅\n\nSuggestions:\n- Continue practising linking longer sentences smoothly.\n- Use a few discourse markers (“to be honest”, “what’s more”) to sound natural.\n'

FEW_SHOT_PART3_CONTENT = '\nExample Examiner Feedback (Content – Part 3)\n---------------------------------------------\n- Length: Each answer expands to 2–4 sentences with reasoning. ✅\n- Content type: Abstract and general, as expected for Part 3. ✅\n- Comparative/Analytical: Uses comparison words like “in contrast”, “nowadays”, “compared to”. ✅\n- Relevance: Answers remain on topic throughout. ✅\n\nExample:\nQ: Do you think people today have more decisions to make than in the past?\nA: Yes, definitely. Nowadays people have far more choices about careers,\neducation, and even where to live. In the past, life was simpler but also more limited.\nThis freedom can be stressful because of the pressure to choose wisely. → Excellent abstract reasoning.\n'

FEW_SHOT_PART3_LANGUAGE = '\nExample Examiner Feedback (Language – Part 3)\n----------------------------------------------\nFluency & Coherence:\n- Expresses complex ideas with logical flow. ✅\n- Occasional reformulation, but overall cohesion strong.\n\nLexical Resource:\n- Uses advanced connectors (“in contrast”, “on the other hand”, “as a result”). ✅\n- Vocabulary fits abstract topics (“pressure”, “opportunity”, “lifestyle”). ✅\n\nGrammar:\n- Complex structures handled well, minor slips in article use. ⚠️\n- Consistent tense control in comparisons between past and present.\n\nSuggestions:\n- Practise adding short examples to support abstract statements.\n- Review conditional and comparative structures to strengthen argumentation.\n'

FINAL_SUMMARY_PROMPT = '\nYou are an IELTS examiner. Using the **already‑generated part‑wise feedback**\n(for Parts\u202f1,\u202f2 and\u202f3) write a concise overall report that ONLY covers the\nthree IELTS skill areas:\n\n1️⃣ Fluency & Coherence  \n2️⃣ Lexical Resource  \n3️⃣ Grammar  \n\nStructure the report with the headings **Strengths**, **Weaknesses**, and\n**Actionable suggestions**.\n\nGuidelines:\n\n* Do NOT repeat the concrete error‑correction tables – they have already been\n  shown in the part‑wise feedback.\n* If you need to illustrate a weakness, you may **quote a short fragment**\n  (one‑ or two‑sentence piece) from the candidate’s answer, e.g.\n  *“*I rather have a small family…*”.  \n  **Do not** label the fragment with a number (“Answer\u202f1”, “the first\n  response”, …) and **do not** give the full corrected sentence.\n* When you mention a grammar or lexical weakness, give a **brief correct‑format hint**\n  (e.g. “use *I would rather …* instead of *I rather …*”).\n* Keep the tone professional, supportive and short (≈\u202f150‑200\u202fwords).\n\nBelow are the six part‑wise feedback blocks (content\u202f+\u202flanguage for each\npart). Use them only as background information; do not copy their wording.\n\n--- Part\u202f1 Content Feedback ---\n{part1_content}\n\n--- Part\u202f1 Language Feedback ---\n{part1_language}\n\n--- Part\u202f2 Content Feedback ---\n{part2_content}\n\n--- Part\u202f2 Language Feedback ---\n{part2_language}\n\n--- Part\u202f3 Content Feedback ---\n{part3_content}\n\n--- Part\u202f3 Language Feedback ---\n{part3_language}\n'


PART_CONTENT_TEMPLATES = {
    "Part 1": (
        "You are an IELTS examiner. Review the full Part 1 transcript below.\n\n"
        "Check and comment on:\n"
        "1. Brevity (2–4 sentences per answer)\n"
        "2. Personalization (is it personal or general)\n"
        "3. Naturalness (conversational)\n"
        "4. Relevance (answers the question directly)\n\n"
        + FEW_SHOT_PART1_CONTENT
        + "\n\nCandidate Transcript:\n{candidate_transcript}\n"
    ),
    "Part 2": (
        "You are an IELTS examiner. Review the full Part 2 transcript below.\n\n"
        + FEW_SHOT_PART2_CONTENT
        + "\n\nCandidate Transcript:\n{candidate_transcript}\n"
    ),
    "Part 3": (
        "You are an IELTS examiner. Review the full Part 3 transcript below.\n\n"
        + FEW_SHOT_PART3_CONTENT
        + "\n\nCandidate Transcript:\n{candidate_transcript}\n"
    ),
}

PART_LANGUAGE_TEMPLATES = {
    "Part 1": (
        "You are an IELTS examiner. Review the full Part 1 transcript below.\n\n"
        "Provide examiner-style feedback on Fluency & Coherence, Lexical Resource, "
        "Grammatical Range & Accuracy, Pronunciation, and Overall performance. "
        "Use only the supplied audio evidence for pronunciation; do not infer it from text.\n\n"
        + FEW_SHOT_PART1_LANGUAGE
        + "\n\nCandidate Transcript:\n{candidate_transcript}\n"
    ),
    "Part 2": (
        "You are an IELTS examiner. Review the full Part 2 transcript below.\n\n"
        "Provide examiner-style feedback on Fluency & Coherence, Lexical Resource, "
        "Grammatical Range & Accuracy, Pronunciation, and Overall performance. "
        "Use only the supplied audio evidence for pronunciation; do not infer it from text.\n\n"
        + FEW_SHOT_PART2_LANGUAGE
        + "\n\nCandidate Transcript:\n{candidate_transcript}\n"
    ),
    "Part 3": (
        "You are an IELTS examiner. Review the full Part 3 transcript below.\n\n"
        "Provide examiner-style feedback on Fluency & Coherence, Lexical Resource, "
        "Grammatical Range & Accuracy, Pronunciation, and Overall performance. "
        "Use only the supplied audio evidence for pronunciation; do not infer it from text.\n\n"
        + FEW_SHOT_PART3_LANGUAGE
        + "\n\nCandidate Transcript:\n{candidate_transcript}\n"
    ),
}

PROOFREAD_PROMPT = (
    "Proofread the IELTS speaking answer below. Keep the candidate's original meaning "
    "and first-person voice. Fix grammar, word choice, punctuation, and sentence flow. "
    "Remove transcript-only event tags such as coughs or long-pause labels. Return only "
    "the corrected answer, with no labels or notes.\n\nCandidate Transcript:\n{candidate_transcript}\n"
)

ARTIFACT_CLEANUP_PROMPT = r"""
You are a certified IELTS speaking examiner.

Given forced-alignment / ASR JSON records for one speaker, identify likely ASR/alignment artefacts conservatively.

IMPORTANT RULES:
1. The reference transcript/word is the primary source of truth.
2. An ASR mismatch alone is NEVER enough to call a genuine pronunciation error.
3. Be conservative when removing rows.
4. Remove a row as an ASR/alignment artefact when the evidence suggests:
   - the recognizer chose a different but acoustically plausible word,
   - word boundaries are likely shifted,
   - insertion/deletion is probably caused by alignment,
   - the reference word is likely understandable to a human listener despite the ASR mismatch.
5. Keep a row as a genuine pronunciation concern only when the available phone/word evidence strongly suggests a real listener could struggle to identify the intended reference word.
6. Do not invent audio evidence that is not present in the JSON.
7. Hesitation tokens such as uh, um, er, erm, ah, eh and hmm are fluency evidence, not pronunciation errors.

Return EXACTLY these four sections:
1. Genuine pronunciation problems
2. Likely ASR / alignment artefacts
For section 2, return a Markdown table with EXACTLY these columns:
| word_index | word (reference) | ASR status / note |
| ---------: | ---------------- | ----------------- |
The first column MUST contain only the numeric word_index.
If there are no likely artefacts, return the table header and no data rows.
3. Word-stress observations
4. Estimated IELTS Pronunciation band

Return plain Markdown only.

JSON DATA:
{json_text}
""".strip()

PER_ANSWER_JSON_PROMPT = r"""
You are an IELTS speaking examiner. Produce feedback for ONE answer, while using the cumulative transcript of its IELTS part as context.

QUESTION:
{question}

CURRENT ANSWER TRANSCRIPT:
{answer_transcript}

PART-SPECIFIC CONTENT INSTRUCTIONS AND EXAMPLE:
{content_prompt}

PART-SPECIFIC LANGUAGE INSTRUCTIONS AND EXAMPLE:
{language_prompt}

CLEAN AUDIO / PRONUNCIATION EVIDENCE FOR THE CURRENT ANSWER:
{pronunciation_evidence}

PROOFREADING INSTRUCTION:
{proofread_instruction}

Return one valid JSON object and nothing else. Use these exact keys:
{{
  "content_feedback": "specific content/delivery feedback",
  "fluency_coherence": "detailed Fluency & Coherence section",
  "lexical_resource": "detailed Lexical Resource section",
  "grammar": "detailed Grammatical Range & Accuracy section",
  "pronunciation": "detailed Pronunciation section based only on audio evidence",
  "short_feedback": "one concise paragraph mentioning all four skills plus relevance/content",
  "proofread_version": "corrected first-person answer only"
}}

Requirements:
- Be specific to this answer and quote only short fragments when useful.
- Keep the short_feedback concise (about 60–110 words) and mention all four scoring skills.
- Do not reproduce IELTS band descriptor wording.
- Do not invent pronunciation details absent from the evidence.
- Treat fillers as Fluency & Coherence evidence, not pronunciation mistakes.
""".strip()

TTS_SUMMARY_PROMPT = r"""
Turn the IELTS Speaking result below into a natural spoken feedback summary of about 180–260 words.
Mention the overall band first, then briefly mention all four criterion bands: Fluency and Coherence, Lexical Resource, Grammatical Range and Accuracy, and Pronunciation. Continue with the strongest points, the most important weaknesses, and three practical priorities. Do not use Markdown, tables, bullet symbols, emojis, abbreviations, file names, or raw metric labels. Do not quote the official band descriptors. Write text that sounds natural when read aloud.

RESULT JSON:
{result_json}
""".strip()

IELTS_SPEAKING_BAND_RUBRIC = {
    9: {
        "fluency_coherence": "Speaks fluently with only rare repetition or self-correction; hesitation is content-related rather than used to search for language. Speaks coherently with fully appropriate cohesive features and develops topics fully and appropriately.",
        "lexical_resource": "Uses vocabulary with full flexibility and precision in all topics and uses idiomatic language naturally and accurately.",
        "grammar": "Uses a full range of structures naturally and appropriately and produces consistently accurate structures apart from slips characteristic of native-speaker speech.",
        "pronunciation": "Uses a full range of pronunciation features with precision and subtlety, sustains flexible use throughout, and is effortless to understand.",
    },
    8: {
        "fluency_coherence": "Speaks fluently with only occasional repetition or self-correction; hesitation is usually content-related and only rarely used to search for language. Develops topics coherently and appropriately.",
        "lexical_resource": "Uses a wide vocabulary readily and flexibly to convey precise meaning, uses less common and idiomatic vocabulary skilfully with occasional inaccuracies, and paraphrases effectively.",
        "grammar": "Uses a wide range of structures flexibly and produces a majority of error-free sentences with only very occasional inappropriacies or basic non-systematic errors.",
        "pronunciation": "Uses a wide range of pronunciation features, sustains flexible use with only occasional lapses, and is easy to understand throughout; first-language accent has minimal effect on intelligibility.",
    },
    7: {
        "fluency_coherence": "Speaks at length without noticeable effort or loss of coherence; may show some language-related hesitation, repetition or self-correction, and uses a range of connectives and discourse markers with some flexibility.",
        "lexical_resource": "Uses vocabulary flexibly for a variety of topics, uses some less common and idiomatic vocabulary with awareness of style and collocation despite some inappropriate choices, and paraphrases effectively.",
        "grammar": "Uses a range of complex structures with some flexibility and frequently produces error-free sentences, though some grammatical mistakes persist.",
        "pronunciation": "Shows all positive Band 6 features and some, but not all, positive Band 8 features.",
    },
    6: {
        "fluency_coherence": "Is willing to speak at length, though coherence may be lost at times because of occasional repetition, self-correction or hesitation; uses a range of connectives and discourse markers but not always appropriately.",
        "lexical_resource": "Has enough vocabulary to discuss topics at length and make meaning clear despite inappropriacies, and generally paraphrases successfully.",
        "grammar": "Uses a mix of simple and complex structures; frequent mistakes may occur with complex structures but rarely cause comprehension problems.",
        "pronunciation": "Uses a range of pronunciation features with mixed control, shows some effective use that is not sustained, and is generally understandable though individual mispronunciations sometimes reduce clarity.",
    },
    5: {
        "fluency_coherence": "Usually maintains speech flow but relies on repetition, self-correction or slow speech; may overuse connectives and discourse markers; simple speech is fluent but complex communication causes fluency problems.",
        "lexical_resource": "Can discuss familiar and unfamiliar topics but uses vocabulary with limited flexibility and attempts paraphrase with mixed success.",
        "grammar": "Produces basic sentence forms with reasonable accuracy and uses a limited range of complex structures that usually contain errors and may cause comprehension problems.",
        "pronunciation": "Shows all positive Band 4 features and some, but not all, positive Band 6 features.",
    },
    4: {
        "fluency_coherence": "Cannot respond without noticeable pauses and may speak slowly with frequent repetition and self-correction; links basic sentences with repetitive simple connectives and some breakdowns in coherence.",
        "lexical_resource": "Can discuss familiar topics but conveys only basic meaning on unfamiliar topics, makes frequent word-choice errors, and rarely attempts paraphrase.",
        "grammar": "Produces basic sentence forms and some correct simple sentences; subordinate structures are rare and frequent errors may lead to misunderstanding.",
        "pronunciation": "Uses a limited range of pronunciation features, attempts control but lapses frequently, and frequent mispronunciations cause some listener difficulty.",
    },
    3: {
        "fluency_coherence": "Speaks with long pauses, has limited ability to link simple sentences, gives only simple responses, and is frequently unable to convey a basic message.",
        "lexical_resource": "Uses simple vocabulary for personal information but has insufficient vocabulary for less familiar topics.",
        "grammar": "Attempts basic sentence forms with limited success or relies on memorised utterances and makes numerous errors except in memorised expressions.",
        "pronunciation": "Shows some Band 2 features and some, but not all, positive Band 4 features.",
    },
    2: {
        "fluency_coherence": "Pauses lengthily before most words and little communication is possible.",
        "lexical_resource": "Produces only isolated words or memorised utterances.",
        "grammar": "Cannot produce basic sentence forms.",
        "pronunciation": "Speech is often unintelligible.",
    },
    1: {
        "fluency_coherence": "No communication is possible.",
        "lexical_resource": "No rateable language.",
        "grammar": "No rateable language.",
        "pronunciation": "No rateable language.",
    },
    0: {
        "fluency_coherence": "Did not attend or produced no rateable response.",
        "lexical_resource": "Did not attend or produced no rateable response.",
        "grammar": "Did not attend or produced no rateable response.",
        "pronunciation": "Did not attend or produced no rateable response.",
    },
}

BAND_MATCHER_PROMPT = r"""
You are scoring one complete IELTS Speaking test. Match the evidence to the internal rubric below.

Rules:
- Score each criterion with a WHOLE band from 0 to 9.
- Judge the whole test, not one isolated answer.
- Fluency and Coherence must use timing, pauses, fillers, repetitions, self-corrections, coherence and topic development.
- Lexical Resource must use vocabulary range, precision, collocation, idiomatic language and paraphrasing across all parts.
- Grammatical Range and Accuracy must use range, complexity, error frequency and whether errors impede meaning.
- Pronunciation must use the CLEANED audio evidence after ASR/alignment artefacts and filler tokens have been excluded from pronunciation error lists.
- Do not copy or quote the rubric descriptors in student-facing text.
- Do not invent evidence.

INTERNAL RUBRIC:
{rubric_json}

WHOLE-TEST EVIDENCE:
{evidence_json}

Return one valid JSON object and nothing else:
{{
  "fluency_coherence": {{"band": 0, "evidence": ["..."], "advice": "..."}},
  "lexical_resource": {{"band": 0, "evidence": ["..."], "advice": "..."}},
  "grammar": {{"band": 0, "evidence": ["..."], "advice": "..."}},
  "pronunciation": {{"band": 0, "evidence": ["..."], "advice": "..."}},
  "strengths": ["..."],
  "weaknesses": ["..."],
  "actionable_suggestions": ["...", "...", "..."]
}}
""".strip()


def rubric_json() -> str:
    return json.dumps(IELTS_SPEAKING_BAND_RUBRIC, ensure_ascii=False, indent=2)
