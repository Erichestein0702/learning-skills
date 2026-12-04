# Troubleshooting

## `xelatex` not found

Install a TeX distribution with XeLaTeX and CTeX:

- Windows: MiKTeX or TeX Live, then `tlmgr install ctex`
- macOS: MacTeX
- Linux: `texlive-xetex`, `texlive-lang-chinese`, `texlive-pictures`

Check with `xelatex --version`.

## `ctexart.cls` not found

```bash
tlmgr install ctex
```

On minimal TeX Live also install `texlive-lang-chinese` (Linux) or the CTeX package
through the MiKTeX console.

## Missing TikZ library

The template loads:

```
decorations.pathmorphing, patterns, calc, arrows.meta, positioning, angles, quotes
```

If a question uses another library (`3d`, `circuitikz`, `pgfplots`), add it to
`templates/notebook.tex`. Do not add packages inside a question's TikZ snippet.

## `ellipse (1.4,0.35)` error

TikZ expects `ellipse (1.4 and 0.35)`. The build script rewrites the comma form, but
fix the source JSON as well.

## Figure is cut off or includes handwriting

- Re-measure the bbox on the original image resolution.
- Tighten the bbox to the printed figure only; exclude handwritten equations.
- If the figure is simple and heavily overlaid, draw it in TikZ with
  `figure_override` instead of cropping.

## Chinese characters show as boxes

- The PDF needs CTeX fonts; install the CTeX package.
- The demo image generator needs a CJK system font. It looks for Microsoft YaHei,
  SimHei, PingFang, and Noto Sans CJK; otherwise it falls back to a Latin font.
- Committed demo images already contain Chinese text, so the demo builds without a
  CJK font.

## Compilation stops at one question

`build_final.py` catches the error line and degrades only that question:

1. remove its figure;
2. replace its block with a placeholder that names the source image.

Search the build log for `degrade` to see which question failed. Fix the underlying
LaTeX or figure and rebuild.

## A page has no answer space

A very tall figure plus a long stem can consume the page. Reduce
`latex.figure_width`, shorten the crop, or set `questions_per_page` to 1 for that
subject.

## Windows path and encoding issues

- Scripts use `pathlib`, so spaces and Chinese folder names are fine.
- Run Python with UTF-8:
  `set PYTHONUTF8=1` (cmd) or `$env:PYTHONUTF8='1'` (PowerShell).
- Do not rewrite UTF-8 source files with PowerShell text pipelines; use an editor or
  Python with explicit `encoding="utf-8"`.

## JSON escapes are broken

Agents must generate JSON through `json.dump`, using raw strings for LaTeX. If a
result file contains `\\frac` where `\frac` was intended, regenerate it with an
emitter script; do not patch escaped strings by hand.

## Count mismatch against the manifest

- A page-edge fragment was counted as a full question → lower `q_count`.
- Sub-questions were counted separately → keep one question object.
- A duplicate screenshot was counted twice → drop one.

Document the resolution in `corrections.json` or the manifest reason, then rerun
validation.

## Duplicate questions in the PDF

`build_final.py` deduplicates identical normalized stems. Near-duplicates with
different wording are kept; remove them through `drop_items` if needed.
