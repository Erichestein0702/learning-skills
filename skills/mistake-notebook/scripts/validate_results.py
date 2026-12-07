# -*- coding: utf-8 -*-
"""Validate transcription results: coverage, counts, schema, LaTeX sanity."""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from common import load_config  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()
    cfg = load_config(args.config)

    problems = []
    rows = []
    files = sorted(cfg["batch_dir"].glob(cfg["result_glob"]))
    if not files:
        print("No result files under", cfg["batch_dir"])
        return 1

    for p in files:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            problems.append(f"{p.name}: invalid JSON: {e}")
            continue
        if isinstance(data, dict):
            data = data.get("items") or data.get("questions") or []
        for q in data:
            q["_file"] = p.name
            rows.append(q)

    seen = Counter()
    subject_q = Counter()
    conf = Counter()
    for q in rows:
        src = q.get("source")
        if not src:
            problems.append(f"{q.get('_file')}: question without source")
            continue
        seen[src] += 1
        subject_q[q.get("subject")] += 1
        conf[q.get("confidence")] += 1
        if not (q.get("stem") or "").strip():
            problems.append(f"{src}: empty stem (seq={q.get('seq')})")
        if not isinstance(q.get("options") or [], list):
            problems.append(f"{src}: options is not a list")
        fig = q.get("figure") or {}
        if fig.get("mode") not in ("none", "tikz", "crop"):
            problems.append(f"{src}: bad figure.mode {fig.get('mode')!r}")
        if fig.get("mode") == "tikz":
            tikz = fig.get("tikz") or ""
            if "tikzpicture" not in tikz:
                problems.append(f"{src}: tikz mode without tikzpicture")
            if tikz.count(r"\begin{tikzpicture}") != tikz.count(r"\end{tikzpicture}"):
                problems.append(f"{src}: unbalanced tikzpicture")
        if fig.get("mode") == "crop" and fig.get("bbox"):
            bbox = fig["bbox"]
            if len(bbox) != 4 or not all(isinstance(v, (int, float)) for v in bbox):
                problems.append(f"{src}: bad bbox {bbox}")
            else:
                img = cfg["root"] / q["subject"] / src
                if img.exists():
                    with Image.open(img) as im:
                        x0, y0, x1, y1 = bbox
                        if min(x0, y0) < 0 or x1 > im.width or y1 > im.height \
                                or x1 <= x0 or y1 <= y0:
                            problems.append(f"{src}: bbox out of image {bbox}")
        stem = q.get("stem") or ""
        if "$" in stem and stem.count("$") % 2:
            problems.append(f"{src}: odd number of $ (seq={q.get('seq')})")
        if re.search(r"(?<!\\)%", stem):
            problems.append(f"{src}: unescaped % (seq={q.get('seq')})")

    manifest = {}
    if cfg["classification_csv"].exists():
        with open(cfg["classification_csv"], encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                manifest[r["file"]] = r
        for src, r in manifest.items():
            if src not in seen:
                problems.append(f"not transcribed: {src}")
                continue
            try:
                expected = int(float(r.get("q_count") or 1))
            except ValueError:
                expected = 1
            if seen[src] != expected:
                problems.append(f"{src}: {seen[src]} questions, manifest {expected}")

    print("=" * 56)
    print("result files", len(files))
    print("questions", len(rows))
    print("subjects", dict(subject_q))
    print("confidence", dict(conf))
    if manifest:
        print("images covered", len(seen), "/", len(manifest))
    print("=" * 56)
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(" -", p)
        return 1
    print("OK: no problems")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
