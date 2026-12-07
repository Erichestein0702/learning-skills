# Workflow details

## Overview

```
screenshots
   │  classify (vision subagents)
   ▼
classification.csv + screenshots table
   │  move files
   ▼
subject folders
   │  transcribe (vision subagents, 20–25 images each)
   ▼
result_*.json
   │  validate
   ▼
build_final
   ├─ questions.sqlite / questions.csv
   └─ PDF/<subject>错题.pdf
```

## Phase 1 — classify

- Input: every image in `原始文件/`.
- Batch size: about 50 images per agent.
- Output: `数据库/分类清单.csv` with columns
  `file,subject,q_count,multi_part,full_page,readable,reason,confidence,batch,location`.
- Apply the rules in `classification-rules.md`.
- Store the same rows in the `screenshots` table.
- Move the images into `<subject>/` or `不相干/`; keep `原始文件/` empty when done.
- Checkpoint: total moved equals total images; no rule violations
  (`q_count >= 4`, `full_page`, or `readable = false` outside `不相干`).

## Phase 2 — plan batches

```bash
python scripts/make_batches.py --config config.json --per-batch 25
```

`pipeline/transcribe_batches/<subject>_<n>.txt` contains one filename per line.
Keep the batch files under version control only if they contain no personal data.

## Phase 3 — transcribe

- One agent per batch file, run in parallel.
- Give the agent the subject, batch file, image folder, result path, and the schema.
- Agents must not edit shared files except their own `emit_*.py` and `result_*.json`.
- Result file naming: `result_<subject>_<n>.json` matching the batch number.
- Checkpoint: every batch agent reports DONE; every source in every batch file
  appears in the results (unless the image is unreadable and was excluded earlier).

## Phase 4 — validate

```bash
python scripts/validate_results.py --config config.json
```

The validator checks:

- result JSON parses;
- subject is configured;
- stem is non-empty;
- options is a list;
- figure mode is `none|tikz|crop`;
- TikZ environment is balanced;
- crop bbox is inside the real image;
- `$` count is even and `%` is escaped;
- if `classification.csv` exists, every image is covered and `q_count` matches.

Count mismatches are usually one of:

1. manifest over-counted a page-edge fragment → reduce `q_count` to the complete
   question count;
2. agent merged sub-questions → expected, keep one object;
3. agent split one question into two → merge them.

Resolve each mismatch explicitly; do not ignore them.

## Phase 5 — build

```bash
python scripts/build_final.py --config config.json
```

Processing order:

1. load all `result_*.json` in `batch_dir`;
2. apply `corrections.json` (drop sources/items, subject fixes, bbox fixes,
   TikZ overrides);
3. strip metadata prefixes and duplicate option labels;
4. drop empty stems;
5. drop every image that still has 4+ questions;
6. deduplicate identical stems;
7. write SQLite and CSV;
8. build one PDF per subject with the LaTeX template;
9. on a compile error, locate the failing question by line number, first drop its
   figure, then replace its block; never abort the whole subject for one question.

## Phase 6 — QA

- Check page counts: `ceil(questions_per_subject / questions_per_page)` plus
  overflow pages.
- Render 3–5 sample pages and inspect formulas, figures, and blank space.
- Run `quality_check.py`; fix truncated stems and missing options.
- Confirm no “render failed” placeholder appears in the PDF text.

## Data model

`screenshots` (classification):

`file, subject, q_count, multi_part, full_page, readable, reason, confidence, batch, location`

`questions` (transcription):

`id, source_file, subject, seq, q_no, stem_latex, options_json, figure_json, confidence, needs_review, notes`

## Configuration

See `config.example.json`. Paths are relative to the config file. Key options:

- `subjects`: folder names and PDF sections.
- `questions_per_page`: 2 or 3.
- `answer_space_cm`: blank space after each question.
- `latex.margin_cm`, `latex.figure_width`, `latex.engine`.
- `batch_dir`, `result_glob`, `classification_csv`.

## Corrections

`corrections.json` is optional and only for manual fixes discovered during
transcription:

```json
{
  "drop_sources": ["bad_page.png"],
  "drop_items": [{"source": "x.png", "field": "q_no", "value": "175"}],
  "subject_fix": {"misclassified.png": "高数"},
  "fix_bbox": {"no_bbox.png": [1235, 740, 1775, 1300]},
  "figure_override": {"handwritten_figure.png": "\\begin{tikzpicture}...\\end{tikzpicture}"}
}
```

Keep this file out of a public repo unless the entries are generic examples.
