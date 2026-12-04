# -*- coding: utf-8 -*-
"""Split images in each subject folder into transcription batches."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import load_config  # noqa: E402

EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--per-batch", type=int, default=25)
    args = ap.parse_args()
    cfg = load_config(args.config)
    out_dir = cfg["batch_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)

    for subject in cfg["subjects"]:
        folder = cfg["root"] / subject
        if not folder.exists():
            print("skip missing folder", folder)
            continue
        files = sorted(p.name for p in folder.iterdir() if p.suffix.lower() in EXTS)
        total = 0
        for i in range(0, len(files), args.per_batch):
            chunk = files[i:i + args.per_batch]
            path = out_dir / f"{subject}_{i // args.per_batch + 1}.txt"
            path.write_text("\n".join(chunk) + "\n", encoding="utf-8")
            total += 1
            print(path, len(chunk))
        print(subject, len(files), "images,", total, "batches")


if __name__ == "__main__":
    main()
