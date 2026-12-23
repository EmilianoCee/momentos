# Feature: Fresh questions in the style of past ones

```json feature
{
  "id": "fresh-questions",
  "title": "Fresh questions in the style of past ones",
  "status": "planned",
  "order": 8,
  "size": "L",
  "needs": [
    "paper-sheets",
    "ladders",
    "grading-scans"
  ],
  "files": [
    "scripts/sheet.py",
    "docs/sheets.md",
    ".claude/skills/sheet/SKILL.md",
    "game/page/practice.js"
  ]
}
```

## Purpose

Never run out of practice. Past papers are few, and some topics have been asked twice in eight years. A fresh question is written by Claude to the pattern of a past one, with its own
ladder, and every number in it is computed by a script. It can be dealt like any other.

## What the learner sees

Under "From where", next to exam, homework and discussion, a fourth choice: `fresh`. On the desk the question is drawn as text and not as a picture, and is labelled "written for you, after SP23 MT Q7".
When a unit has fewer than three unseen questions left, Practice says so, with a button that copies "write fresh questions for <unit>" for Claude.

## Rules

- A fresh question keeps the pattern (the topics, the kinds of part, the points, the length) and changes the situation, the numbers and what is asked first. Changed numbers alone are not enough: that
  tests memory.
- It is private, in `learner/questions/`, because it follows a past paper.
- It is dealt only when its check script has been run and passes. A question with no numbers says why there is nothing to check.
- It counts for less than a real one in the deal: times 0.8, so that real ones go first.
- It never makes up a whole paper, so it cannot earn an exam badge.
- It has its own ladder. The ladder of the question that it follows is never shown for it.

## Data

`learner/questions/<course-slug>/<id>.json`:

```json
{"schema": 1, "question": "EECS 127 FRESH1 Q3", "after": "EECS 127 SP23 MT Q7", "text": "markdown with TeX", "minutes": 14,
 "parts": {"a": {"topic": "lagrangian", "task": "derive", "of": 6, "cue": "...", "hint": "...", "solution": "...", "answer": "...", "move": "..."}},
 "check": "checks/fresh1_q3.py"}
```

`FRESH1` is the batch, so that names have the shape that `split_item` reads. `task` is a key of `TASKS` in `scripts/sheet.py`. No new line in the log: a sheet names the question as it names any other.

## Steps

1. In `scripts/sheet.py`, add `fresh_questions(folder, course)`: read the files, and return entries of the same shape as `pool` gives, with `sort` "fresh", `source` "<course> FRESH1", `year` the
   newest year in the pool, no `pictures`, and `text` from the file. Give `pool` the folder, and let it add them. `pool` is cached by the times of its files: add these files to that key.
2. Add `"FRESH"` to `SORTS`. In `item_name` and in the pattern in `scripts/momentos.py`, make sure that `EECS 127 FRESH1 Q3a` splits into `EECS 127 FRESH1 Q3` and `a`. Add that case to the self-test.
3. In `question_text`, return `text` when the entry has it.
4. In `ladder`, look for the rungs of a fresh question in its own file. `ladder_problems` then checks them as it checks any other.
5. In `choose`, multiply the score of a fresh question by 0.8. In `whole_exams`, leave "fresh" out.
6. In `stock`, add for each unit how many unseen questions are left, as `left: [{unit, questions}]`. Describe it in `docs/game-page.md`.
7. In `practice.js`, show the hint and the button when the chosen unit has fewer than three left.
8. In the `sheet` skill, add the steps for writing one: read the past question, write down its pattern in one line, write the new situation, solve it, write the check script, write the ladder, run `ladders`.
9. Write three for one unit of a current course, by the skill, and work through one on a copy of the record.

## Checks

- `python3 scripts/sheet.py selftest` has cases for: dealt when checked, not dealt when its check is missing, never part of a whole paper, its own ladder.
- `python3 scripts/sheet.py ladders` runs the check scripts of the fresh questions too.
- `python3 scripts/check.py leaks` passes: nothing of them is in a tracked file.

## Done means

- "Deal the sheet" with only `fresh` chosen gives a sheet that can be worked, locked, handed in and graded like any other.
- A reader who knows the past question could not answer the fresh one from memory.
