# -*- coding: utf-8 -*-
"""Scan the questions table for incomplete stems and duplicate option labels."""
import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import load_config  # noqa: E402

PATTERNS = {
    "truncated markers": r"截断|遮挡|无法辨认|看不清|题干被|仅见|残片",
    "leading option label": r"^\s*[\(\（]?[A-E][\)\）][.．、]",
    "leading numbering": r"^\s*\d+\s*[.．、]",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()
    cfg = load_config(args.config)
    db = cfg.get("sqlite_path") or cfg["database_dir"] / "mistakes.sqlite"
    if not Path(db).exists():
        print("database not found:", db)
        return 1
    con = sqlite3.connect(db)
    rows = con.execute(
        "SELECT subject, source_file, q_no, stem_latex, options_json "
        "FROM questions").fetchall()
    print("questions", len(rows))
    for label, pat in PATTERNS.items():
        hits = [r for r in rows if re.search(pat, r[3] or "")]
        print(label, len(hits))
        for r in hits[:5]:
            print("   ", r[0], r[1], r[2], "|", (r[3] or "")[:70])
    missing = [r for r in rows if re.search(r"（\s*）|\(\s*\)", r[3] or "")
               and r[4] in ("[]", "", None)]
    print("choice questions without options", len(missing))
    for r in missing[:10]:
        print("   ", r[0], r[1], r[2], "|", (r[3] or "")[:70])
    bad = []
    for r in rows:
        for i, o in enumerate(json.loads(r[4] or "[]")):
            if re.match(rf"^\s*[\(（]?{chr(65+i)}[\)）]?[.．、:：]", str(o), re.I):
                bad.append((r[1], r[2], o))
    print("option labels left", len(bad))
    for b in bad[:5]:
        print("   ", b)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
