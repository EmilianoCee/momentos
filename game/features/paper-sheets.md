# Feature: Paper sheets

```json feature
{
  "id": "paper-sheets",
  "title": "Paper sheets",
  "status": "built",
  "size": "L",
  "needs": [
    "ladders",
    "question-pictures"
  ],
  "files": [
    "scripts/sheet.py",
    "game/page/practice.js",
    "game/page/desk.js",
    "docs/sheets.md",
    ".claude/skills/sheet/SKILL.md"
  ]
}
```

## Purpose

The main way to climb past L2. Real questions from past exams, homework and discussions, worked on paper or on a tablet, with a clock, a ladder of help, and a grade for each part.

## What the learner sees

Practice asks how long, from where, and about what, and deals whole questions that fit. [Play](play-button.md), on Today, asks nothing. The desk shows one question as it was printed, with its own clock. For each part: lock the
answer with a confidence, [mark it against the answer](result-at-once.md), then open the cue, the hint and the solution, one at a time. At the end: drop the scan, hand in, and read the grade under each part. "Worksheet" prints the sheet, one
question to a page, or saves it as a PDF for a tablet.

## Rules

These are the rules of a practice sheet. A [ranked](ranked.md) sheet picks its questions in another way and opens no rung before the lock, and [a whole paper](exam-sittings.md) keeps its ladders shut to the end.

- The deal weighs what each topic needs, how ready the learner is for it, how heavily it is examined, how new the paper is, and how it mixes with what is already on the sheet.
- The newest midterm and the newest final are never dealt in pieces. They are kept for a timed run.
- **Lock first.** A rung opened before the lock is help: the answer then pays half, or a tenth after the solution. After the lock, the ladder is free, to check yourself.
- A question beat the learner when they earned less than 70% of it on their own. It can come back after three days. Settling it then pays 25 XP.
- A question is not dealt twice within 30 days otherwise. One that was never touched is free again as soon as its sheet is put away: no rung, no lock, and less than 60 seconds on its clock.
- **The twist.** When the ladder has one, one extra part asks what would change if a value moved, or where the idea stops working. Past exams seldom ask that, and L3 and L4 need it.

## Data

Reads the curriculum (which topic each past question tests), `course-survey/` (the pictures and points) and `learner/ladders/`. Writes `sheet`, `rung`, `lock`, `mark`, `lap`,
`handin`, `close` and `blank` lines. Scans go to `learner/scans/<sheet>/`, which git ignores.

## Steps

1. How questions are weighed is in `weighed` and `ready` in `scripts/sheet.py`. Print a few deals before and after a change, for a new course and for one that is half climbed.
2. The minutes and the kind for each task are in `TASKS`. The points and the minutes of a paper come from `course-survey/`.
3. A new line for the log goes through `LINES` in `scripts/gamebase.py`.

## Checks

- `python3 scripts/sheet.py selftest` passes.
- `python3 scripts/sheet.py pool "EECS 127"` counts the questions, and how many can be shown.
- An unopened rung is not in what `/api/state` returns.

## Done means

- A sheet can be worked from start to grade without opening another file.
- Nothing from a past paper is in a tracked file.
