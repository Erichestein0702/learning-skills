# -*- coding: utf-8 -*-
"""Shared config loading and text normalization."""
import json
import re
from pathlib import Path

DEFAULTS = {
    "root": ".",
    "subjects": ["高数", "线性代数", "大学物理"],
    "irrelevant": "不相干",
    "raw_dir": "原始文件",
    "database_dir": "数据库",
    "pdf_dir": "PDF",
    "figures_dir": "figures",
    "batch_dir": "pipeline/transcribe_batches",
    "result_glob": "result_*.json",
    "classification_csv": "数据库/分类清单.csv",
    "questions_per_page": 2,
    "answer_space_cm": 6.2,
    "title_pattern": "{subject}错题",
    "source_size": [2944, 1840],
    "latex": {
        "engine": "xelatex",
        "margin_cm": 2.2,
        "figure_width": 0.55,
    },
}


def load_config(path):
    path = Path(path).resolve()
    raw = json.loads(path.read_text(encoding="utf-8"))
    cfg = dict(DEFAULTS)
    cfg.update(raw)
    latex = dict(DEFAULTS["latex"])
    latex.update(raw.get("latex") or {})
    cfg["latex"] = latex
    cfg["root"] = (path.parent / cfg["root"]).resolve()
    for key in ("database_dir", "pdf_dir", "figures_dir", "batch_dir"):
        cfg[key] = (cfg["root"] / cfg[key]).resolve()
    cfg["classification_csv"] = (cfg["root"] / cfg["classification_csv"]).resolve()
    cfg["config_path"] = path
    return cfg


def sanitize_text(s):
    """Escape LaTeX specials outside math mode, leaving $...$ intact."""
    parts = str(s).split("$")
    out = []
    for i, seg in enumerate(parts):
        if i % 2 == 0:
            seg = re.sub(r"(?<!\\)([&%#_^~])", r"\\\1", seg)
        out.append(seg)
    return "$".join(out)


def clean_stem(stem, q_no=None):
    """Strip source metadata prefixes and return (stem, q_no)."""
    stem = stem or ""
    m = re.match(r"^\s*【([^】]{1,20})】\s*", stem)
    if m:
        if not q_no:
            q_no = m.group(1)
        stem = stem[m.end():]
    stem = re.sub(r"^(?:[一二三四五六七八九十]+、)?(?:解答题|填空题|选择题)"
                  r"[：:].*?[。.]\s*", "", stem)
    stem = re.sub(r"^\d+\s*[.．、]\s*", "", stem)
    stem = re.sub(r"^（本题满分\s*\d+\s*分）\s*", "", stem)
    stem = re.sub(r"^\s*（\s*(?:19|20)\d{2}[^）]{0,12}）\s*", "", stem)
    return stem, q_no


def clean_options(options):
    """Remove duplicated A./B./C. labels from option strings."""
    out = []
    for i, opt in enumerate(options or []):
        letter = chr(ord("A") + i)
        out.append(re.sub(rf"^\s*[\(（]?{letter}[\)）]?[.．、:：]?\s*",
                          "", str(opt), count=1, flags=re.I))
    return out
