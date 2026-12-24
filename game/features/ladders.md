# Feature: Ladders: cue, hint, solution

```json feature
{
  "id": "ladders",
  "title": "Ladders: cue, hint, solution",
  "status": "built",
  "size": "M",
  "needs": [],
  "files": [
    "scripts/sheet.py",
    "docs/sheets.md",
    "game/page/maths.js",
    ".claude/skills/sheet/SKILL.md"
  ]
}
```

## Purpose

Help that comes in the right size. A cue names the sign to look for and the method it calls for. A hint gives the first step. The solution comes last. Looking at one step less than the
whole answer is what makes the next problem easier.

## What the learner sees

Three buttons under each part, opened in order. The answer, in one line, as soon as the part is locked. After the grade: the move, one line that says "when you see this, do that".

## Rules

- One ladder a question, with rungs for each part. The cue has the form: what you see → **what to do**. The hint is one step, never the answer. The solution starts with the
  picture, then the steps, then a check.
- Every number in a solution is computed by a script in `learner/ladders/checks/`, or the file says why it cannot be.
- A question with new numbers is a new question, with its own ladder.
- The `answer` of a part holds all that a full answer must have, in one line: the learner marks their own work against it.
- Homework that is still open for credit has a cue and a hint, and no solution and no answer. Its ladder says so with `credit_until`.
- A ladder may hold a **twist**: a `predict` question (what changes when this moves?) and a `limit` question (what happens at zero, or at infinity?), each with its solution.

## Data

`learner/ladders/<course>/<paper>-<question>.json`, in the format of [docs/sheets.md](../../docs/sheets.md). Private, because it follows a past paper closely.

## Steps

Follow the `sheet` skill. In short:

1. `python3 scripts/sheet.py show` names each ladder file that is missing, and where to read the question.
2. Solve the question first, without the official solution. Then compare, if there is one.
3. Write the check script, then the ladder, then `python3 scripts/sheet.py ladders`.

## Checks

- `python3 scripts/sheet.py ladders` says that every ladder is in order. It runs the check scripts, and names every TeX command that the page cannot draw.

## Done means

- Someone stuck on the part can go on after the cue, without having read the answer.
- The numbers were checked by a script that was run.
