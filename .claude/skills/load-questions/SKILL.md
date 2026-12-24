---
name: load-questions
description: Put past exams, homework or discussions into the practice pool, so that the game can deal them. Use for 'load the questions of <course>', 'I added past exams' and 'index these papers'.
---

# Load past questions

A paper becomes useful when the program knows its questions: what each tests, what it is worth, and where on the page it is. Everything here stays on this machine, except the topic tags in the curriculum. The formats are in `docs/sheets.md` and `docs/curricula.md`.

## Steps

1. **Does the course have a curriculum?** Look for `curricula/<course>.json`. If there is none, do the `add-course` skill first: without topics there is nothing to tag.
2. **Find the new files** in `course-materials/<course>/`. Read the first page of each: the term, the kind of exam, its printed length, the points, and whether it holds solutions. Do not trust the file's name.
3. **Name each source** as the curriculum does: course, term, kind, as in `EECS 127 SP24 MT`. A name never changes once it is used.
4. **Add it to `course-survey/files.json`:** the file, its solutions if there are any, and the printed minutes. A paper with the answers written on it goes in as `solutions` of the clean one. When there is no clean one, it is both `file` and `solutions`, and its questions are shown only where `cuts` names strips without an answer (`docs/sheets.md`).
5. **Table its questions** in `course-survey/`, one row for each part: `source_id`, `item`, `tags`, `task`, `points`, `note`. The tasks are the keys of `TASKS` in `scripts/sheet.py`. The note says in your own words, in under 15 words, what the part asks. Use a cheaper model for the reading, at most three at a time, and check a tenth of the rows yourself.
6. **Tag the curriculum:** add the item to `assessed` of the concept that it mainly tests, by the rules in `docs/curricula.md`. One item can be in more than one concept. The first one that matches by task is the one it counts for. A part that needs an idea the present course does not have gets the tag `outside:<idea>` in the table and goes into no concept.
7. **Cut the pictures:** `python3 scripts/materials.py scan --source "EECS 127 SP24 MT"`, then `python3 scripts/materials.py check`.
8. **Look at every new picture.** It must show the whole question, its figures, and nothing of the next one. No solution, no answer written in the margin. Put many on one page with a small script and take a screenshot: it is quick, and it is where the mistakes show. A scan, or a figure that sits above its own heading, needs `cuts`.
9. **Build and check:** `python3 scripts/build.py`, `python3 scripts/check.py`, and `python3 scripts/sheet.py pool "<course>"`, which counts what can be dealt and shown.

## Checks

- `python3 scripts/materials.py check` reports no problems.
- `python3 scripts/check.py leaks personal curricula` passes. The only tracked change is in `curricula/`.

## Done means

- `python3 scripts/sheet.py pool "<course>"` counts every question of the new papers, and says which of them cannot be shown and why.
- No picture shows an answer.
- The learner was told which papers are kept unseen for a timed run: the newest midterm and the newest final.
