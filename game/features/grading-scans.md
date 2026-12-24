# Feature: Handing in and grading

```json feature
{
  "id": "grading-scans",
  "title": "Handing in and grading",
  "status": "built",
  "size": "M",
  "needs": [
    "paper-sheets"
  ],
  "files": [
    "scripts/sheet.py",
    "game/page/desk.js",
    ".claude/skills/grade/SKILL.md"
  ]
}
```

## Purpose

Turn a page of handwriting into evidence that can be trusted. Claude reads the work and decides three things for each part: the points, the level it showed, and the first wrong step.
Everything else comes from the log.

## What the learner sees

Drop a PDF or photos on the sheet, or attach them in the chat, and say "grade my sheet". The grade then appears under each part, with the first wrong step in orange and what the topic now holds.

## Rules

- All the parts of a sheet are graded together, or none.
- The topic, the kind of question, the aim, the confidence and the help come from the log. The grader cannot change them.
- The grader does not learn how the learner marked the work. What was added after the lock, in a new colour, is left out.
- The level shown follows the anchors in [docs/quiz-protocol.md](../../docs/quiz-protocol.md), not the points: a right number with no reason shows L2 at most.
- A part with nothing on the page is `blank`. It earns no points, and it is not evidence: not having had the time shows nothing about the level.
- The grade is dated by the day the sheet was handed in.

## Data

Writes one line of evidence for each part, with `item` (the question's name), `points` and `of`. Reads the scans in `learner/scans/<sheet>/`.

## Steps

1. To change what the grader is told, change `briefing` in `scripts/sheet.py` and the `grade` skill together.
2. To change what a grade must hold, change `grade_problems`. Its messages are read by a model: say what was expected.

## Checks

- `python3 scripts/sheet.py selftest` passes.
- A grade with one bad row writes nothing at all.

## Done means

- Two graders with the same scan would give the same level, or could say which anchor they read differently.
- The learner can see, for each part, the first step that went wrong.
