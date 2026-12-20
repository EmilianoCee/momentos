# 0013. Tools show the idea; practice questions live elsewhere

Status: accepted, 2026-12-17.

## Context

Every tool had a "Predict, then try" section: three or four questions with the answers folded away. They sat on
the same page as the figure that gives the answer away, they were never graded or recorded, and the same kind of
question was already being written for the quizzes, the rubric seeds and the workbook chapters.

## Options

- **Keep the section in every tool.** Questions in two places, and the ones on the tool page are never evidence.
- **Drop the section and put prediction questions where answers are graded.** One place for questions.

## Decision

From now on a tool has no "Predict, then try" section and no practice questions. Prediction questions go in the
topic's `predict` seeds in `rubrics/<folder>.json`, the quizzes and the workbook chapters. `scripts/check.py` no
longer asks for the section, and the template, the plan format and the build and plan skills leave it out.

## Consequences

- A plan has no "Predict, then try" section. An older plan that has one keeps it, and the builder leaves it off
  the page.
- Tools built before this still carry the section until someone takes it out. The first two to lose it are
  `systems/region-of-convergence.html` and its z-plane twin, which never had it.
