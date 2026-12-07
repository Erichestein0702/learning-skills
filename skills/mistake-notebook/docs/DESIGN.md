# Design

## Goal

Package the mistake-notebook workflow as a reusable Claude Code skill without
shipping any personal screenshots or third-party question content.

## Boundaries

- The skill orchestrates vision subagents; it does not bundle an OCR engine.
- Scripts handle deterministic work: batching, validation, merging, LaTeX layout.
- All project-specific paths, subjects, and layout values live in `config.json`.
- Manual exceptions live in an optional `corrections.json`.

## Components

| Component | Responsibility |
|---|---|
| `SKILL.md` | Trigger, hard rules, four-phase workflow |
| `scripts/make_batches.py` | Split subject folders into agent batches |
| `scripts/validate_results.py` | Coverage, schema, LaTeX, bbox checks |
| `scripts/build_final.py` | Merge, normalize, SQLite/CSV, crop, PDF |
| `scripts/quality_check.py` | Incomplete stems and duplicate option labels |
| `scripts/init_project.py` | Project skeleton and config |
| `templates/notebook.tex` | CTeX + TikZ print layout |
| `demo/` | Synthetic end-to-end fixture |

## Data flow

1. Screenshots → classification manifest → subject folders.
2. Subject folders → batches → vision agents → `result_*.json`.
3. Results + corrections → normalized question set.
4. Question set → SQLite/CSV and one PDF per subject.

## Failure handling

- Invalid or incomplete questions are dropped before build, not repaired silently.
- A LaTeX error is located by line number; only the offending question degrades
  (figure removed, then block replaced), so one bad entry cannot break a subject.
- Compilation success requires `xelatex` exit code 0 and a produced PDF.

## Privacy

`.gitignore` excludes raw screenshots, PDFs, figures, and databases. The demo is
generated from self-authored text and contains no third-party material.
