# -*- coding: utf-8 -*-
"""Merge transcription JSON -> SQLite/CSV -> per-subject PDF."""
import argparse
import csv
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from common import clean_options, clean_stem, load_config, sanitize_text  # noqa: E402


def load_corrections(cfg):
    p = cfg["root"] / "corrections.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def dropped(src, q, corr):
    if src in set(corr.get("drop_sources") or []):
        return True
    for item in corr.get("drop_items") or []:
        if item.get("source") != src:
            continue
        field = item.get("field", "source")
        if field == "source" or q.get(field) == item.get("value"):
            return True
    return False


def load_questions(cfg, corr):
    qs = []
    files = sorted(cfg["batch_dir"].glob(cfg["result_glob"]))
    if not files:
        print("No result files under", cfg["batch_dir"])
    for p in files:
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("items") or data.get("questions") or []
        for q in data:
            src = q.get("source")
            if not src or dropped(src, q, corr):
                continue
            q["subject"] = (corr.get("subject_fix") or {}).get(src, q.get("subject"))
            stem, q_no = clean_stem(q.get("stem"), q.get("q_no"))
            q["stem"] = stem
            q["q_no"] = q_no
            q["options"] = clean_options(q.get("options"))
            q["_file"] = p.name
            qs.append(q)
    before = len(qs)
    qs = [q for q in qs if (q.get("stem") or "").strip()]
    print("drop empty stem", before - len(qs))
    counts = {}
    for q in qs:
        counts[q["source"]] = counts.get(q["source"], 0) + 1
    over = {s for s, n in counts.items() if n >= 4}
    if over:
        print("drop images with >=4 questions:", ", ".join(sorted(over)))
    qs = [q for q in qs if q["source"] not in over]
    return dedupe(qs)


def dedupe(qs):
    seen, out = {}, []
    for q in qs:
        key = re.sub(r"[\s{}]", "", q.get("stem") or "")
        if len(key) >= 30 and key in seen:
            print("dup skip", q.get("source"), "same as", seen[key])
            continue
        if len(key) >= 30:
            seen[key] = q.get("source")
        out.append(q)
    return out


def crop_figure(q, wd, cfg, corr):
    fig = q.get("figure") or {}
    if fig.get("mode") != "crop" or q.get("source") in (corr.get("figure_override") or {}):
        return None
    bbox = fig.get("bbox") or (corr.get("fix_bbox") or {}).get(q.get("source"))
    if not bbox or len(bbox) != 4:
        return None
    src = cfg["root"] / q["subject"] / q["source"]
    if not src.exists():
        print("figure missing", src)
        return None
    try:
        im = Image.open(src)
        x0, y0, x1, y1 = [int(v) for v in bbox]
        x0, x1 = sorted((max(0, x0), min(im.width, x1)))
        y0, y1 = sorted((max(0, y0), min(im.height, y1)))
        if x1 - x0 < 20 or y1 - y0 < 20:
            return None
        fdir = wd / "figs"
        fdir.mkdir(exist_ok=True)
        out = fdir / f"{Path(q['source']).stem}_{q.get('seq', 1)}.png"
        im.crop((x0, y0, x1, y1)).save(out)
        return f"figs/{out.name}"
    except Exception as e:  # noqa: BLE001
        print("crop failed", q.get("source"), e)
        return None


def tex_block(q, idx, fig_path, cfg, corr, stage=0):
    q = dict(q)
    if stage >= 1:
        q["figure"] = {"mode": "none"}
    if stage >= 2:
        q["stem"] = "【render failed: %s】" % q.get("source", "")
        q["options"] = []
        q["figure"] = {"mode": "none"}
    stem = sanitize_text((q.get("stem") or "").strip())
    lines = [r"\noindent\textbf{%d.} " % idx + stem.replace("\n", r"\par ")]
    opts = q.get("options") or []
    if opts:
        lines.append(r"\begin{enumerate}")
        lines.append(r"\renewcommand{\labelenumi}{\Alph{enumi}.}")
        lines.extend(r"  \item " + sanitize_text(o) for o in opts)
        lines.append(r"\end{enumerate}")
    fig = q.get("figure") or {}
    override = (corr.get("figure_override") or {}).get(q.get("source"))
    if override:
        lines.append(r"\begin{center}" + override + r"\end{center}")
    elif fig.get("mode") == "tikz" and fig.get("tikz"):
        tikz = re.sub(r"(ellipse\s*)\(([^()]*),([^()]*)\)", r"\1(\2 and \3)",
                      fig["tikz"])
        lines.append(r"\begin{center}" + tikz + r"\end{center}")
    elif fig_path:
        width = cfg["latex"]["figure_width"]
        lines.append(r"\begin{center}\includegraphics[width=%.2f\linewidth]{%s}"
                     r"\end{center}" % (width, fig_path))
    lines.append(r"\par\vspace{%scm}" % cfg["answer_space_cm"])
    return "\n".join(lines)


def assemble(qs, wd, cfg, corr, stages, head_lines):
    body, spans = [], []
    line = head_lines
    per_page = int(cfg["questions_per_page"])
    for i, q in enumerate(qs, 1):
        blk = tex_block(q, i, crop_figure(q, wd, cfg, corr), cfg, corr,
                        stages.get(i, 0))
        n = blk.count("\n") + 1
        spans.append((line, line + n - 1, i))
        body.append(blk)
        line += n
        if per_page and i % per_page == 0 and i != len(qs):
            body.append(r"\newpage")
            line += 1
    return "\n".join(body), spans


def compile_pdf(subject, qs, cfg, corr):
    wd = cfg["root"] / "pipeline" / "build_final" / subject
    if wd.exists():
        shutil.rmtree(wd)
    wd.mkdir(parents=True)
    template_path = Path(cfg.get("template") or
                         Path(__file__).resolve().parents[1] / "templates" /
                         "notebook.tex")
    template = template_path.read_text(encoding="utf-8")
    title = cfg["title_pattern"].format(subject=subject)
    head, tail = template.split("%%BODY%%")
    head = head.replace("%%TITLE%%", title).replace(
        "%%MARGIN%%", str(cfg["latex"]["margin_cm"]))
    head_lines = head.count("\n")
    stages = {}
    for _ in range(60):
        body, spans = assemble(qs, wd, cfg, corr, stages, head_lines)
        tex = head + body + tail
        (wd / f"{subject}.tex").write_text(tex, encoding="utf-8")
        pdf_path = wd / f"{subject}.pdf"
        if pdf_path.exists():
            pdf_path.unlink()
        engine = cfg["latex"]["engine"]
        for _pass in range(2):
            r = subprocess.run([engine, "-interaction=nonstopmode",
                                "-halt-on-error", f"{subject}.tex"],
                               cwd=wd, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
        if r.returncode == 0 and pdf_path.exists():
            return pdf_path
        errline = None
        for pat in (r"^l\.(\d+)", r"line (\d+)"):
            m = re.search(pat, r.stdout, re.M)
            if m:
                errline = int(m.group(1))
                break
        if not errline:
            print("PDF failed (no line)", subject, r.stdout[-1000:])
            return None
        target = next((i for a, b, i in spans if a <= errline <= b), None)
        if target is None:
            print("PDF failed in preamble", subject, "line", errline)
            return None
        if stages.get(target, 0) >= 3:
            print("PDF failed after degrade", qs[target - 1].get("source"))
            return None
        stages[target] = stages.get(target, 0) + 1
        print("  degrade", subject, "q", target, "stage", stages[target],
              qs[target - 1].get("source"))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()
    cfg = load_config(args.config)
    corr = load_corrections(cfg)
    qs = load_questions(cfg, corr)
    print("questions", len(qs))

    db_dir = cfg["database_dir"]
    db_dir.mkdir(parents=True, exist_ok=True)
    cfg["pdf_dir"].mkdir(parents=True, exist_ok=True)

    csv_path = db_dir / "questions.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["source", "subject", "seq", "q_no", "confidence",
                    "needs_review", "stem", "options_json", "figure_mode", "notes"])
        for q in qs:
            w.writerow([q.get("source"), q.get("subject"), q.get("seq"),
                        q.get("q_no"), q.get("confidence"),
                        int(bool(q.get("needs_review"))), q.get("stem"),
                        json.dumps(q.get("options") or [], ensure_ascii=False),
                        (q.get("figure") or {}).get("mode", "none"),
                        q.get("notes", "")])

    con = sqlite3.connect(cfg.get("sqlite_path") or db_dir / "mistakes.sqlite")
    con.execute("DROP TABLE IF EXISTS questions")
    con.execute("""CREATE TABLE questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, source_file TEXT, subject TEXT,
        seq INTEGER, q_no TEXT, stem_latex TEXT, options_json TEXT,
        figure_json TEXT, confidence TEXT, needs_review INTEGER, notes TEXT)""")
    for q in qs:
        con.execute("INSERT INTO questions(source_file,subject,seq,q_no,stem_latex,"
                    "options_json,figure_json,confidence,needs_review,notes) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (q.get("source"), q.get("subject"), q.get("seq"), q.get("q_no"),
                     q.get("stem"),
                     json.dumps(q.get("options") or [], ensure_ascii=False),
                     json.dumps(q.get("figure") or {}, ensure_ascii=False),
                     q.get("confidence"), int(bool(q.get("needs_review"))),
                     q.get("notes", "")))
    con.commit()
    con.close()

    for subject in cfg["subjects"]:
        sub = [q for q in qs if q.get("subject") == subject]
        print(subject, len(sub))
        if not sub:
            continue
        pdf = compile_pdf(subject, sub, cfg, corr)
        if not pdf:
            continue
        name = cfg["title_pattern"].format(subject=subject) + ".pdf"
        out = cfg["pdf_dir"] / name
        shutil.copy2(pdf, out)
        print("PDF", out)
    print("CSV", csv_path)


if __name__ == "__main__":
    main()
