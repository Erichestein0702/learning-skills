---
name: study-note
description: 把一章知识点排成米色纸底、青绿标题条、TikZ 图解、公式块和易错框的 PDF 学习笔记。Use when the user asks for 大学物理/高数/线代的知识点总结、图解笔记、知识卡片、章节速查 PDF, or wants a chapter turned into a printable visual study note.
---

# Study Note（图解知识总结）

把“一章知识点”做成一本彩色小讲义：米白纸底、青绿标题条、公式块、图解、易错框。不是教材搬运，是“一句话结论 + 公式 + 图 + 哪里错”。

## 何时使用

- 用户说“把这章整理成知识点总结 / 图解笔记 / 知识卡片 / 速查 PDF”
- 用户给出一章标题、考纲、课件或知识点列表，想要一份能打印/发群的 PDF
- 用户想要“像讲义一样好看”，但不要教材体

不适用于：纯文字笔记、Anki 卡片、PPT。

## 工作流

### 0. 确认范围

最少确认：学科、章节、教材版本/考纲、输出路径、目标页数（默认 12–20 页）。
用户没说时按默认执行，不追问。

### 1. 读版式与结构

开始前读：

- `references/layout-guide.md`：颜色、宏、分页、图的要求
- `references/note-structure.md`：一章怎么拆、每页怎么写

### 2. 列大纲

先给 4–6 个大节，每节 2–4 页：

1. 总览 / 知识地图
2. 核心概念（2–3 个）
3. 核心公式（带适用条件）
4. 典型图景（2–4 张图）
5. 易错点 + 做题顺序
6. 公式速查（可选）

不要按教材目录逐节抄；按“学生会在哪里卡住”重排。

### 3. 生成 LaTeX

复制 `assets/note-template.tex` 到项目目录，替换：

- `@@TITLE@@`、`@@SUBTITLE@@`、`@@KEYWORDS@@`、`@@COVER_FIGURE@@`、`@@FOOTNOTE@@`
- `@@BODY@@` 换成各节内容（可拆成 `sec1_*.tex` 后 `\input`）

使用模板里的宏：

- `\topic{标题}{右侧小字}`：青绿满宽标题条
- `\subtopic{标题}`：青绿小节
- `\formula{...}`：公式块
- `\notebox{提示}{...}`：青绿浅底提示
- `\warnbox{易错}{...}`：橙红浅底警告
- `\key{...}` / `\bad{...}`：行内强调

图用 TikZ 画；复杂照片/条纹才用 `\includegraphics`。不要直接贴教材扫描图。

### 4. 编译与检查

```bash
python scripts/build_note.py path/to/main.tex --preview
```

检查：

- 有没有 overfull / 内容出界
- 每页是否至少有一个视觉锚点
- 公式条件是否写全
- 图里的角度、方向、距离是否标清
- 页数是否在目标范围

### 5. 交付

输出：

- PDF 路径
- LaTeX 源文件目录
- 一页“本章最该记住的 3 句话”（可选，放在聊天里）

## 硬规则

1. 不复制教材/讲义原文；用自己的话重写。
2. 每个核心公式必须写适用条件。
3. 每节至少 1 个“一句话结论”、1 个易错点。
4. 一页不要超过 2 张图、4 个公式块。
5. 不用 `enumitem`；环境不一定装。
6. 图必须承担信息，不做装饰图。
7. 不确定的公式/符号，标注“需核对”，不要硬编。

## 示例

`examples/optics/` 是一份完整的大学物理光学总结（16 页），可以直接看结构、配色、TikZ 图写法。

## 参考

- `references/layout-guide.md`
- `references/note-structure.md`
- `examples/optics/optics.pdf`
