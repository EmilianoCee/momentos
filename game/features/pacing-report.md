# Feature: Pacing report

```json feature
{
  "id": "pacing-report",
  "title": "Pacing report",
  "status": "planned",
  "order": 6,
  "size": "M",
  "needs": [
    "paper-sheets"
  ],
  "files": [
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/practice.js"
  ]
}
```

## Purpose

Learn pacing from what really happened. Every sheet records how long each question took. This shows where the time goes, and whether it buys points.
[The result at once](result-at-once.md) shows the time of one question while it is fresh. This shows the pattern of many.

## What the learner sees

A panel under "Your sheets", once ten questions have a time and a grade. One dot for each question: across, the time used as a share of the printed time. Up, the share of the points earned with no help. Two lines
divide it at 100% of the time and at 70% of the points, and each corner has a name: settled, slow but right, rushed, stuck. Below it, two sentences that the program writes, such as "Half your questions
take more than 1.3 times their printed time. Proofs take 1.7 times theirs."

## Rules

- Only questions with a lap of at least one minute, from sheets that are graded. The newest 40.
- The sentences come from numbers: the median of the ratio, and the kind of question with the highest median when it has at least three questions and is 0.2 above the rest.
- No praise, no blame, and no advice beyond one rule: "stuck" dots carry a link that deals a sheet on that topic.
- It pays nothing, and no challenge depends on being fast at the cost of points. "Beat the clock" already asks for half the points.

## Data

Reads the `lap` lines and the grades. Writes nothing. New in the state: `pace: {rows: [{question, date, ratio, own, kind, topic}], median, slowest: {kind, median, questions}}`.

## Steps

1. In `scripts/sheet.py`, add `pace(sheets)`, a function of the sheets that returns the shape above, and `null` with fewer than ten rows. The kind of a question is the kind of its longest part.
2. Add it to `Game.state` in `scripts/game.py`, and describe it in `docs/game-page.md`.
3. In `practice.js`, draw it with `Game.s`: 460 by 260, the ratio from 0 to 2.5 across with anything beyond on the edge, the share from 0 to 1 up. A dot is a link to its sheet, with the question's name as its title. Time is
   purple.
4. Write the two sentences in the page from the numbers. Leave one out when its number is missing.

## Checks

- `python3 scripts/sheet.py selftest`: a made-up record with twelve timed questions gives the median that you work out by hand. One with nine gives `null`.
- The figure can be read with the colours taken away.

## Done means

- The learner can say, after ten seconds, which kind of question costs them the most time.
