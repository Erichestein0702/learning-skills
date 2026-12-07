---
name: mistake-notebook
description: Turn a folder of exam-question screenshots into classified, transcribed, printable PDF mistake notebooks (错题本). Use when the user has screenshots of math, linear algebra, or physics questions and asks to classify them, transcribe the stems, build a question bank, or generate PDFs with answer space.
---

# Mistake Notebook

Build a printable mistake notebook from screenshots: classify each image, transcribe
only the printed question stems into LaTeX, store them in SQLite/CSV, and compile one
PDF per subject.

## When to use

Trigger when the user points at a folder of question screenshots and asks for
"错题本", "整理错题", "分类这些题", "转成 PDF", or a categorized question bank.

Do **not** use it to solve the questions. The output is a blank workbook.

## Hard rules

1. **Questions per image**: 1–3 distinct questions → transcribe. 4 or more, a full
   exam page, or a page of only solutions → move to the irrelevant folder.
2. **Stems only**: transcribe printed question text and printed options. Ignore
   handwritten notes, printed solutions, page headers/footers, watermarks, and
   difficulty/year labels.
3. **Figures**: simple diagrams (free-body, circuits, ray paths, springs) → redraw in
   TikZ. Screenshots, interference patterns, complex apparatus → crop the original
   with a pixel bbox.
4. **Unreadable or truncated**: if the stem or options are cut off, drop that
   question (or the whole image) rather than reconstructing from the solution.
5. **PDF layout**: no metadata, no horizontal rules, blank answer space after each
   question, 2–3 questions per page. Default: 2 questions, 6.2 cm space.
6. **Never commit personal screenshots or generated PDFs** to a public repository.

## Workflow

### 0. Initialize

```bash
python scripts/init_project.py /path/to/project --subjects 高数,线性代数,大学物理
```

This creates `原始文件/`, subject folders, `数据库/`, `PDF/`, `figures/`,
`pipeline/transcribe_batches/`, and `config.json`. Edit `config.json` for page size,
subjects, answer space, and LaTeX settings. Copy `corrections.example.json` to
`corrections.json` only when manual fixes are needed.

### 1. Classify

Put all screenshots in `原始文件/`. Spawn vision subagents in batches of about 50
images. Use the classifier prompt in `references/subagent-prompts.md`.

Each image produces one row:

```csv
file,subject,q_count,multi_part,full_page,readable,reason,confidence,batch,location
```

Write `数据库/分类清单.csv` and load it into the `screenshots` table. Enforce the
hard rules before moving files. Then move each image into its subject folder (or
`不相干/`) and update `location`.

### 2. Transcribe

Split each subject folder into batches of 20–25 images:

```bash
python scripts/make_batches.py --config config.json --per-batch 25
```

Spawn one subagent per batch. Give it the batch file and the transcription schema in
`references/transcription-schema.md`. Each agent writes an `emit_*.py` using raw
strings and `json.dump(..., ensure_ascii=False)`, then produces `result_*.json` in
`pipeline/transcribe_batches/`.

Never hand-escape LaTeX backslashes in JSON.

### 3. Validate

```bash
python scripts/validate_results.py --config config.json
```

Fix missing images, wrong question counts, empty stems, malformed TikZ, and
out-of-image bboxes before building.

### 4. Build

```bash
python scripts/build_final.py --config config.json
```

This merges results, deduplicates, drops empty stems and images with 4+ questions,
writes `数据库/mistakes.sqlite` and `questions.csv`, crops figures, and compiles one
PDF per subject into `PDF/`. Compilation degrades a bad question (drop figure, then
replace the block) instead of failing the whole subject.

Optional quality scan:

```bash
python scripts/quality_check.py --config config.json
```

## Demo

```bash
python scripts/make_demo.py
python scripts/build_final.py --config demo/config.json
python scripts/validate_results.py --config demo/config.json
```

The demo uses two self-made math screenshots and one unrelated English screenshot.
Expected output: `demo/PDF/高数错题.pdf` (one page, two questions).

## References

- `references/workflow.md` — detailed phase checkpoints
- `references/classification-rules.md` — boundary cases
- `references/transcription-schema.md` — JSON fields and LaTeX conventions
- `references/subagent-prompts.md` — copy-paste prompts
- `references/troubleshooting.md` — TinyTeX, fonts, TikZ failures
