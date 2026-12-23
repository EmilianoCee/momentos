# Feature: Drills

```json feature
{
  "id": "drills",
  "title": "Drills",
  "status": "built",
  "size": "M",
  "needs": [
    "xp-and-ranks"
  ],
  "files": [
    "scripts/drill.py",
    "drills/signals.py",
    "docs/drills.md",
    "game/page/today.js"
  ]
}
```

## Purpose

Let the levels up to L2 move without waiting for anyone. A script writes a number question, marks the answer, and says which mistake the wrong number points to.

## What the learner sees

A question on the page with a box to type in, and five buttons for how sure you are. After the answer: right or not, the usual mistake if it is one, and the steps.

## Rules

- A drill is `compute` at L2. It moves a topic up to L2 and no further, because a number does not show a reason.
- The numbers come from a seed, so the same drill can be drawn again and marked the same way.
- "I do not know" is an answer. It shows L0, and it shows the steps.

## Data

Forms are Python functions in `drills/<folder>.py`. Writes a `drill` line with the topic, the form and the seed. The answer becomes a line of evidence, by `drill:<form>`.

## Steps

Follow [docs/drills.md](../../docs/drills.md). A form is one function that returns the question, the answer, the usual wrong answers, and the steps. The topics that most need
one are named by `python3 scripts/drill.py missing "EECS 127"`.

## Checks

- `python3 scripts/check.py drills` passes. It runs every form on many seeds.

## Done means

- Each answer is computed in two ways that do not share code.
- Each usual mistake gives a different number from the right answer, on every seed.
