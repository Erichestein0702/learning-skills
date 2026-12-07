# Classification rules

Every image gets exactly one subject: a subject name or `不相干`.

## Decision table

| Condition | Decision |
|---|---|
| 1–3 distinct questions, readable | Keep, assign subject |
| 4+ distinct questions | `不相干` (exam page) |
| Full page of a paper / whole section | `不相干` |
| Only a solution, no printed stem | `不相干` |
| Stem or options heavily cut off / unreadable | `不相干` |
| English, politics, or other non-target subject | `不相干` |
| Duplicate of another image | Keep one, mark the other `不相干` |
| Sub-questions (1)(2)(3) of one stem | One question, not several |

## Counting questions

- Count **distinct numbered stems**, not sub-questions.
- A screenshot showing the tail of question 3 and the start of question 4 counts as
  the one complete question; do not create a fragment entry.
- If a second question is only partially visible at the page edge, transcribe the
  complete one and skip the fragment.

## Boundary examples

| Image | Decision | Why |
|---|---|---|
| A lecture page with a definition and one example | `不相干` | Teaching material, not a question |
| A page with 5 multiple-choice questions | `不相干` | 4+ rule |
| A single question with parts (1)(2)(3) | Keep as 1 | Sub-questions belong together |
| A question plus its printed solution | Keep | Transcribe the stem, ignore the solution |
| A screenshot of only sub-question (2) | `不相干` | Stem context missing |
| A photo of a phone screen with two questions and a toolbar | Keep if both stems readable | Toolbars can be cropped/ignored |

## Confidence

- `high`: all text and options readable.
- `medium`: minor occlusion, inferred from clear context.
- `low`: substantial text missing; prefer `不相干` instead of a low-quality entry.

Record the reason in `reason`; keep `q_count` as the number of distinct questions.
