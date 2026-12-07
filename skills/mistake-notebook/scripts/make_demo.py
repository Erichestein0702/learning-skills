# -*- coding: utf-8 -*-
"""Generate a tiny synthetic demo: two math screenshots + one unrelated one."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1] / "demo"
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
]


def font(size):
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw(name, folder, lines, subject):
    img = Image.new("RGB", (1600, 1000), "white")
    d = ImageDraw.Draw(img)
    y = 90
    for text, size in lines:
        d.text((90, y), text, fill="black", font=font(size))
        y += int(size * 1.7)
    path = ROOT / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return path.name


def main():
    q1 = draw("demo_q1.png", "高数", [
        ("高数 · 示例题", 34),
        ("1. 求极限", 44),
        ("lim  (sin x) / x", 48),
        ("x→0", 36),
    ], "高数")
    q2 = draw("demo_q2.png", "高数", [
        ("高数 · 示例题", 34),
        ("2. 设矩阵", 44),
        ("A = [[1, 2], [3, 4]]", 46),
        ("求 |A|。", 44),
    ], "高数")
    draw("demo_en.png", "不相干", [
        ("English · unrelated", 34),
        ("Choose the correct word:", 42),
        ("She ___ to school every day.", 40),
        ("A. go   B. goes   C. going", 38),
    ], "不相干")

    data = [
        {
            "source": q1, "subject": "高数", "seq": 1, "q_no": "1",
            "stem": r"求极限 $\displaystyle\lim_{x\to 0}\frac{\sin x}{x}$。",
            "options": [],
            "figure": {"mode": "none", "tikz": "", "bbox": None, "caption": ""},
            "needs_review": False, "confidence": "high", "notes": "demo",
        },
        {
            "source": q2, "subject": "高数", "seq": 2, "q_no": "2",
            "stem": r"设矩阵 $A=\begin{pmatrix}1&2\\3&4\end{pmatrix}$，求 $|A|$。",
            "options": [],
            "figure": {"mode": "none", "tikz": "", "bbox": None, "caption": ""},
            "needs_review": False, "confidence": "high", "notes": "demo",
        },
    ]
    out = ROOT / "pipeline" / "transcribe_batches" / "result_demo.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
    print("demo written to", ROOT)


if __name__ == "__main__":
    main()
