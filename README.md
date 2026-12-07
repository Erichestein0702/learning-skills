# Learning Skills

A small monorepo of Claude Code skills for study workflows: turn screenshots into mistake notebooks, and turn chapters into visual study-note PDFs.

[中文说明](#中文说明) · [Skills](#skills) · [Install](#install) · [Structure](#structure)

## Skills

| Skill | What it does | Trigger examples | Deps |
|---|---|---|---|
| [`mistake-notebook`](skills/mistake-notebook/) | 题目截图 → 分类 → 题干转录 → 错题本 PDF / SQLite | “把错题本整理成三份 PDF” | Python, Pillow, XeLaTeX + ctex |
| [`study-note`](skills/study-note/) | 一章知识点 → 米色纸底、青绿标题条、TikZ 图解、公式块、易错框的 PDF | “把这章整理成图解笔记” | Python, XeLaTeX + ctex + TikZ |

`study-note` ships a complete 16-page optics example: [`skills/study-note/examples/optics/optics.pdf`](skills/study-note/examples/optics/optics.pdf).

## Install

### Option A — plugin marketplace (recommended)

```text
/plugin marketplace add Erichestein0702/learning-skills
/plugin install mistake-notebook@learning-skills
/plugin install study-note@learning-skills
```

### Option B — copy / symlink

macOS / Linux:

```bash
git clone https://github.com/Erichestein0702/learning-skills.git
cd learning-skills
./install.sh              # copy
./install.sh --link       # symlink
```

Windows PowerShell:

```powershell
git clone https://github.com/Erichestein0702/learning-skills.git
cd learning-skills
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

The scripts install each `skills/<name>` into `~/.claude/skills/<name>`.

Manual single skill:

```bash
cp -r skills/study-note ~/.claude/skills/study-note
```

## Structure

```text
learning-skills/
├─ .claude-plugin/marketplace.json
├─ skills/
│  ├─ mistake-notebook/   SKILL.md · scripts/ · references/ · demo/
│  └─ study-note/         SKILL.md · assets/ · scripts/ · references/ · examples/optics/
├─ install.sh
├─ install.ps1
├─ README.md
├─ CHANGELOG.md
└─ LICENSE
```

Each skill is self-contained: `SKILL.md` is the main document, plus its own `references/`, `scripts/`, and assets. New skills go under `skills/<name>/`.

## Requirements

- Python 3.10+
- [Pillow](https://pypi.org/project/Pillow/) for `mistake-notebook`
- XeLaTeX with CTeX and TikZ for both skills
- PyMuPDF optional, only for preview rendering

## 中文说明

这个仓库把常用的学习类 Claude Code skill 收在一起：

- **mistake-notebook**：把题目截图分类、转录成题干，生成按科目分的错题本 PDF，并写入 SQLite/CSV。
- **study-note**：把一章知识点排成彩色小讲义——米白纸底、青绿标题条、公式块、TikZ 图、易错框。`examples/optics/` 是一份 16 页的大学物理光学总结。

安装后直接对 Claude 说“用 study-note 把这章整理成 12 页笔记”或“用 mistake-notebook 整理这个文件夹”。

## A note on the old name

This repository was previously named `mistake-notebook`, then `claude-skills`. GitHub redirects the old URLs and git remotes, but new links should use `learning-skills`.

## License

MIT. See [LICENSE](LICENSE).
