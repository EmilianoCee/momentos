# Feature: Loading past questions

```json feature
{
  "id": "question-pictures",
  "title": "Loading past questions",
  "status": "built",
  "size": "M",
  "needs": [],
  "files": [
    "scripts/materials.py",
    "docs/sheets.md",
    ".claude/skills/load-questions/SKILL.md"
  ]
}
```

## Purpose

Get past papers into the game. A file in `course-materials/` is of no use until the program knows which questions it holds, what each tests, what it is worth, and where on the page it is.

## What the learner sees

Nothing, until a sheet shows the question exactly as it was printed.

## Rules

- Every question is named once, as in `EECS 127 SP24 MT Q1a`, and the name never changes.
- The curriculum says which topic it tests. `course-survey/` says what it is worth and what it asks for. The pictures are cut from the paper.
- A picture never shows a solution. A paper that has the answers on it is left out.
- All of it stays on this machine. `course-materials/`, `course-survey/` and the pictures are ignored by git.

## Data

`course-survey/files.json` (which file is which paper), `course-survey/pictures/index.json` (which picture is which question), the tables in `course-survey/`, and the tags in
`curricula/<course>.json`.

## Steps

Follow the `load-questions` skill. In short: put the file in `course-materials/`, add its line to `course-survey/files.json`, table its questions, tag them in the curriculum, then
`python3 scripts/materials.py scan` and look at the pictures.

## Checks

- `python3 scripts/materials.py check` reports no problems.
- `python3 scripts/sheet.py pool "<course>"` counts the new questions as shown.

## Done means

- Each new question was looked at once, and shows the whole question and no answer.
