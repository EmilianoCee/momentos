# 0014. An in-class quiz counts as an exam item

Status: accepted, 2026-12-21.

## Context

EECS 127 had no midterm in Spring 2026. It had four short quizzes, taken in discussion with no notes, worth 20% of the
grade. The identifiers knew midterms, finals, homework, discussions, labs and practice, but not quizzes, so those
items were skipped without a word.

## Options

- **Count a quiz like homework,** at 0.5 in the scope term. That hides the only graded test before the final.
- **Count a quiz item like an exam item.** It is timed, graded and closed-book, which is what the exam weight measures.

## Decision

`SP26 QUIZ2 Q1a` is a valid identifier, and it counts as an exam item: 1, halved for every 4 years of age. A final still
counts every exam, now with quizzes. Preparing for `QUIZ2` counts quizzes of that number and unnumbered midterms.

## Consequences

- A course that replaces its midterm with quizzes gets sensible weights and targets.
- A quiz is shorter than a midterm but its parts count the same. With four quizzes the effect is small.
