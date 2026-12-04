# Transcription schema

Each result file is a JSON array (or `{"items": [...]}`) with one object per question.

```json
{
  "source": "Screenshot_20260101-120000_1.png",
  "subject": "高数",
  "seq": 1,
  "q_no": "280",
  "stem": r"求 $\displaystyle\int_0^1 x^2\,\mathrm{d}x$。",
  "options": [r"$1/3$", r"$1/2$"],
  "figure": {
    "mode": "none | tikz | crop",
    "tikz": "",
    "bbox": [0, 0, 100, 100],
    "caption": ""
  },
  "needs_review": false,
  "confidence": "high | medium | low",
  "notes": ""
}
```

## Field rules

- `source`: exact filename, including extension.
- `subject`: must match a configured subject folder.
- `seq`: question index within that source, starting at 1.
- `q_no`: printed question number if visible; otherwise `null`.
- `stem`: LaTeX. Inline math in `$...$`, display math in `\[...\]` or
  `\displaystyle` inside `$...$`. Keep line breaks as `\n`, which becomes `\par`.
- `options`: printed options only, without the leading `A.`/`(A)` label. The build
  script also strips duplicated labels defensively.
- `figure.mode`:
  - `none` — no figure.
  - `tikz` — complete `\begin{tikzpicture}...\end{tikzpicture}` in `tikz`.
  - `crop` — pixel bbox `[x0, y0, x1, y1]` in the original image.
- `needs_review`: true for occlusion, ambiguous symbols, or reconstructed text.
- `confidence`: `high`, `medium`, or `low`.
- `notes`: short free text, not printed in the PDF.

## What not to transcribe

- Handwritten working, answers, or corrections.
- Printed solutions and answer boxes.
- Headers, footers, page numbers, watermarks, app UI, status bars.
- Difficulty labels and source labels such as “2021 数一” (the build script strips
  leading year prefixes, but agents should not add them).

## Emit pattern

Never hand-escape backslashes into JSON. Write a Python emitter with raw strings:

```python
import json
DATA = [
    {
        "source": "q1.png",
        "subject": "高数",
        "seq": 1,
        "q_no": None,
        "stem": r"求 $\lim_{x\to 0}\frac{\sin x}{x}$。",
        "options": [],
        "figure": {"mode": "none", "tikz": "", "bbox": None, "caption": ""},
        "needs_review": False,
        "confidence": "high",
        "notes": "",
    },
]
with open("result_batch_1.json", "w", encoding="utf-8") as f:
    json.dump(DATA, f, ensure_ascii=False, indent=1)
```

## Figure conventions

- Simple schematic: TikZ. Keep it small (under 10 cm wide).
- `ellipse` requires `x radius and y radius`; `ellipse (1.4,0.35)` is invalid TikZ.
  The build script rewrites this common mistake, but emit `ellipse (1.4 and 0.35)`.
- Crop bbox must lie inside the source image. Measure on the original resolution,
  not on the displayed preview.
- Prefer no figure over a wrong figure.

## LaTeX conventions

- Use `\mathrm{d}` for differentials, `\vec{F}`, `\omega`, `E_k`.
- Use `\begin{pmatrix}` for matrices, `\begin{cases}` for piecewise functions.
- Do not use `enumitem`; the template uses native `enumerate`.
- Do not include document-level commands such as `\documentclass` or `\usepackage`.
