# -*- coding: utf-8 -*-
"""Compile a study-note LaTeX project and optionally render a preview."""
import argparse
import shutil
import subprocess
from pathlib import Path


def compile_tex(tex: Path, engine: str = "xelatex") -> Path:
    tex = tex.resolve()
    if not tex.exists():
        raise SystemExit(f"not found: {tex}")
    for _ in range(2):
        r = subprocess.run(
            [engine, "-interaction=nonstopmode", "-halt-on-error", tex.name],
            cwd=tex.parent, capture_output=True, text=True,
            encoding="utf-8", errors="replace")
    pdf = tex.with_suffix(".pdf")
    if r.returncode != 0 or not pdf.exists():
        tail = (r.stdout or "")[-3000:]
        raise SystemExit("compile failed:\n" + tail)
    return pdf


def render_preview(pdf: Path, out_dir: Path, pages: int = 4):
    try:
        import fitz
    except ImportError:
        print("PyMuPDF not installed; skip preview")
        return []
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    paths = []
    for i in range(min(pages, doc.page_count)):
        p = out_dir / f"page_{i + 1:02d}.png"
        doc[i].get_pixmap(dpi=110).save(p)
        paths.append(p)
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tex", help="path to main.tex")
    ap.add_argument("--out", help="copy final PDF to this path")
    ap.add_argument("--engine", default="xelatex")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--preview-dir", default="preview")
    args = ap.parse_args()

    pdf = compile_tex(Path(args.tex), args.engine)
    if args.out:
        out = Path(args.out).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pdf, out)
        print("PDF", out)
    else:
        print("PDF", pdf)

    if args.preview:
        out_dir = Path(args.preview_dir)
        if not out_dir.is_absolute():
            out_dir = pdf.parent / out_dir
        out_dir = out_dir.resolve()
        for p in render_preview(pdf, out_dir):
            print("preview", p)


if __name__ == "__main__":
    main()
