# -*- coding: utf-8 -*-
"""Create a project skeleton and config.json for a new mistake notebook."""
import argparse
import json
import shutil
from pathlib import Path

SKELETON = ["原始文件", "数据库", "PDF", "figures",
            "pipeline/transcribe_batches"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="project folder")
    ap.add_argument("--subjects", default="高数,线性代数,大学物理")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    for d in SKELETON:
        (root / d).mkdir(parents=True, exist_ok=True)
    for s in [x.strip() for x in args.subjects.split(",") if x.strip()]:
        (root / s).mkdir(exist_ok=True)

    example = Path(__file__).resolve().parents[1] / "config.example.json"
    cfg = json.loads(example.read_text(encoding="utf-8"))
    cfg["subjects"] = [x.strip() for x in args.subjects.split(",") if x.strip()]
    out = root / "config.json"
    out.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print("created", root)
    print("config", out)
    print("next: put screenshots in 原始文件/ and edit config.json if needed")


if __name__ == "__main__":
    main()
