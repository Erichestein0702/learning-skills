# Subagent prompts

Replace the bracketed values. Keep each batch small enough for one agent
(about 50 images for classification, 20–25 for transcription).

## Classifier prompt

```text
You are an image classifier for a mistake-notebook pipeline.

Input: the files listed in [BATCH_FILE]. Images are in [RAW_DIR].
For every image, open it and decide:
- subject: one of [SUBJECTS], or 不相干 (irrelevant)
- q_count: number of distinct printed question stems (sub-questions count as one)
- multi_part: true if the stem has (1)(2)(3) sub-questions
- full_page: true if the image is a whole exam page or a page of many questions
- readable: false if the stem or options are mostly cut off / unreadable
- reason: short Chinese explanation
- confidence: high | medium | low

Rules:
1. 1–3 questions → subject; 4+ questions or full page → 不相干.
2. Only solutions, definitions, or lecture notes → 不相干.
3. Non-target subjects (English, politics, etc.) → 不相干.
4. A partially visible neighbor question at the page edge is not counted.

Output one CSV row per image, in input order:
file,subject,q_count,multi_part,full_page,readable,reason,confidence,batch,location

Write the rows to [OUTPUT_CSV] with UTF-8-SIG. Do not move files.
Reply with: counts per subject, number of 不相干, and any boundary cases.
```

## Transcriber prompt

```text
You transcribe printed exam questions into LaTeX for a mistake notebook.
Do not solve them. Do not move files. Do not generate PDFs.

Input: the images listed in [BATCH_FILE], under [SUBJECT_DIR].
Subject for this batch: [SUBJECT].

For every image, Read it and transcribe every complete printed question.
Follow the schema in references/transcription-schema.md exactly.

Key rules:
- Printed stems and printed options only; ignore handwriting, printed solutions,
  headers, footers, page numbers, watermarks, and app UI.
- Multiple sub-questions belong to one question object.
- Options: drop the leading A./B./C. label.
- Figure: simple diagram → TikZ; screenshot/complex apparatus → crop with a pixel
  bbox measured on the original image.
- If a stem or its options are cut off, skip that question; if the whole image is
  unreadable, return no question for it and say so.
- Never hand-escape backslashes. Write emit_[BATCH_ID].py with raw strings and
  json.dump(..., ensure_ascii=False, indent=1).

Output: [RESULT_JSON], a JSON array. Validate that it parses and that every source
in the batch file appears at least once (unless unreadable).

Reply with: DONE [BATCH_ID], question count, needs_review count, and up to five
medium/low-confidence items.
```

## Orchestrator checklist

- Launch one agent per batch file, in parallel.
- Do not launch a duplicate for a batch already running.
- After all agents finish, run `validate_results.py`.
- Investigate every count mismatch before building; do not silently accept it.
- Ask the user only when a boundary case changes the subject assignment.
