# mistake-notebook（错题本流水线）

一个 Claude Code skill：把一堆题目截图整理成**按科目分类、题干转录、可打印**的错题本 PDF。

[English README](README.md)

## 它能做什么

1. **分类**：逐张判断科目（高数 / 线代 / 大物），或归入「不相干」。
2. **转录**：只转录印刷题干、选项和必要图形；公式转 LaTeX，简单图 TikZ 重绘，复杂图裁原图。
3. **成书**：写入 SQLite / CSV，并按科目生成 PDF；每页 2 题、题后留白、不印任何元数据。

它**不解题**，产物是一本空白练习册。

## 环境要求

- Python 3.10+
- Pillow：`pip install pillow`
- XeLaTeX + CTeX + TikZ（TeX Live / MiKTeX / MacTeX 安装 `ctex` 宏包）
- Claude Code（分类与转录由视觉子 agent 完成）

PyMuPDF 可选，只用于渲染预览页。

## 安装为 Claude Code skill

macOS / Linux：

```bash
git clone https://github.com/Erichestein0702/learning-skills.git
mkdir -p ~/.claude/skills
cp -r learning-skills/skills/mistake-notebook ~/.claude/skills/mistake-notebook
```

Windows PowerShell：

```powershell
git clone https://github.com/Erichestein0702/learning-skills.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse learning-skills\skills\mistake-notebook "$HOME\.claude\skills\mistake-notebook"
```

之后直接对 Claude 说「把这个文件夹里的错题整理成 PDF」即可。

## 新项目快速开始

```bash
python scripts/init_project.py ./我的错题本 --subjects 高数,线性代数,大学物理
# 把截图放进 我的错题本/原始文件/
```

让 Claude 完成分类和转录后：

```bash
python scripts/validate_results.py --config 我的错题本/config.json
python scripts/build_final.py --config 我的错题本/config.json
```

产物：

- `我的错题本/PDF/高数错题.pdf` 等三份
- `我的错题本/数据库/mistakes.sqlite`
- `我的错题本/数据库/questions.csv`

## 跑通示例

仓库自带 3 张自制截图（2 道数学题 + 1 道英语题）及对应转录 JSON，不含任何第三方题目。

```bash
python scripts/make_demo.py
python scripts/validate_results.py --config demo/config.json
python scripts/build_final.py --config demo/config.json
```

预期生成 `demo/PDF/高数错题.pdf`：1 页 2 题；副本在 `demo/expected/`。

## 目录结构

```
SKILL.md                  skill 定义与工作流
scripts/                  分类 -> 转录 -> 校验 -> 成书
templates/notebook.tex    CTeX + TikZ 模板
references/               规则、schema、子 agent 提示词、排错
demo/                     合成输入、结果 JSON、期望 PDF
config.example.json       项目配置
corrections.example.json  可选的人工修正
```

## 工作流要点

1. **分类**：每张图判断科目与题数；1–3 题保留，≥4 题、整页试卷、纯解答页、不可读 → 不相干。
2. **转录**：每 20–25 张一批交给一个视觉子 agent；只取印刷题干，忽略手写、解析、页眉页脚。
3. **校验**：核对图片覆盖、题数、空题干、TikZ 配平、bbox 越界、`$` 配平。
4. **成书**：合并去重 → SQLite/CSV → 裁图 → XeLaTeX 编译；单题编译失败自动降级，不拖垮整科。

详细规则见 `references/`。

## 隐私与版权

本流水线面向**你自己有权使用的题目截图**。请不要公开传播教材扫描件、付费题库或考研真题的排版内容。仓库不包含任何第三方题目；示例图由 `scripts/make_demo.py` 生成。

`原始文件/`、`PDF/`、`figures/`、`*.sqlite` 已被 `.gitignore` 排除。

## 许可

MIT，见 [LICENSE](LICENSE)。
