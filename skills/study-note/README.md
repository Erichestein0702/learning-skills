# study-note

把一章知识点排成“彩色小讲义”PDF 的 Claude Code skill。

- 米白纸底、青绿标题条、橙红易错框
- 公式独立成块，带适用条件
- TikZ 画光路/透镜/双缝/光栅/偏振
- 每节：一句话结论 + 公式 + 图 + 易错点

## 安装

从仓库根目录安装全部 skill：

```bash
./install.sh
```

或只复制本目录：

```bash
cp -r skills/study-note ~/.claude/skills/study-note
```

Windows：

```powershell
Copy-Item -Recurse skills\study-note "$HOME\.claude\skills\study-note"
```

## 使用

对 Claude 说：

> 用 study-note 把大学物理“光的干涉”整理成 12 页知识总结。
> 用 study-note 把这份考纲排成图解笔记。

## 依赖

- XeLaTeX + ctex（TinyTeX/TeX Live/MiKTeX）
- Python 3.10+（`scripts/build_note.py` 只用标准库；预览需要 PyMuPDF）
- TikZ（模板已加载 `arrows.meta,calc,patterns,decorations.pathmorphing`）

## 手动编译

```bash
python scripts/build_note.py examples/optics/main.tex --preview
```

## 目录

```
SKILL.md
assets/note-template.tex      # 空白模板（含全部宏）
scripts/build_note.py         # 编译 + 可选预览
references/layout-guide.md    # 配色、宏、分页、图
references/note-structure.md  # 一章怎么拆
examples/optics/              # 16 页完整示例 + PDF
```

## 版式

| 元素 | 用法 |
|---|---|
| `\topic{标题}{小字}` | 青绿满宽标题条 |
| `\subtopic{标题}` | 青绿小节 |
| `\formula{...}` | 公式块 |
| `\notebox{提示}{...}` | 青绿浅底 |
| `\warnbox{易错}{...}` | 橙红浅底 |
| `\key{}` / `\bad{}` | 行内强调 |

## 边界

- 不复制教材/讲义原文，用自己的话重写。
- 不贴教材扫描图；示意图用 TikZ。
- 公式不确定时标注“需核对”，不要硬编。
