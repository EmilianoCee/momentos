# Feature: Sitting a whole paper

```json feature
{
  "id": "exam-sittings",
  "title": "Sitting a whole paper",
  "status": "built",
  "size": "S",
  "needs": [
    "paper-sheets",
    "grading-scans"
  ],
  "files": [
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/practice.js"
  ]
}
```

## Purpose

Practice the exam itself: the length, the order, the clock, and deciding what to leave. It is the only place where 100% on an exam can be earned before the real one.

## What the learner sees

A list of whole past papers, the ones kept unseen first. "Sit it" deals every question of the paper with its printed time. The ladders stay closed until it is handed in.

## Rules

- All the questions, in their order, with the printed points. No twist.
- No rung can be opened before the hand-in. After it, all of them can.
- The first sitting of a paper pays 200 XP times the share of the points. A second one pays the answers, and no more than that.
- 70%, 90% and 100% have a badge each. The share is of all the points on the paper, so a blank part counts against it.
- The newest midterm and the newest final are kept unseen, and so is any paper that the profile names under `reserved`, until they have been sat.

## Data

A `sheet` line with `"mode": "exam"`. `whole_exams` in `scripts/sheet.py` lists the papers that have every question.

## Steps

1. To keep another paper unseen, add its name to `reserved` in the front matter of the learner's profile.
2. To add a paper, follow the `load-questions` skill. It can be sat when every question is in the table and can be shown.

## Checks

- `python3 scripts/sheet.py selftest` covers closed ladders, blank parts and the share.
- `python3 scripts/game.py selftest` covers the pay for a first and a second sitting.

## Done means

- A paper sat with one part blank cannot earn 100%.
