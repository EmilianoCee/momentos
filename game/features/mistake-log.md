# Feature: The mistake log

```json feature
{
  "id": "mistake-log",
  "title": "The mistake log",
  "status": "planned",
  "order": 7,
  "size": "M",
  "needs": [
    "grading-scans"
  ],
  "files": [
    "scripts/game.py",
    "game/page/climb.js"
  ]
}
```

## Purpose

Keep the mistakes in one place, in the words they were graded in. The first wrong step is the most useful line in a graded page, and today it is seen once and lost.

## What the learner sees

A second part of Climb, at `#climb/mistakes`. Open ones first: the first wrong step, the question it came from, the topic, the date. Closed ones below, folded, with the date and the answer that closed them. Each open one
has two buttons: "practice this", which deals a sheet on the topic, and the words to copy for Claude: "quiz me on <topic>".

## Rules

- A mistake is a `misstep` in a line of evidence. It is open until the topic is answered right at that level or higher, by the rule that `scripts/learner.py` already keeps.
- The same topic can have several. Only the newest can be open, as in the record.
- Nothing can be edited or dismissed on the page. It closes by being answered.

## Data

Reads the evidence. Writes nothing. New in the state: `mistakes: [{date, topic, title, text, item, sheet, open, closed_on}]`, the newest 60. `sheet` is the id when the answer came from one.

## Steps

1. In `replay` in `scripts/game.py`, the facts already say when an answer closed a misstep. Collect each misstep there with its date and `item`, and set `closed_on` when a later fact closes it.
2. Add `mistakes` to the state, and describe it in `docs/game-page.md`.
3. In `climb.js`, draw it when the address ends in `/mistakes`, and add a link to it at the top of Climb with the number that are open.
4. "Practice this" posts `/api/sheet` with the `topic` and 25 minutes.

## Checks

- `python3 scripts/game.py selftest`: a misstep, then a right answer at the same level, gives one closed mistake with the right date. A right answer at a lower level leaves it open.
- The number that are open is the number of topics for which `learner.py show` prints an open misstep.

## Done means

- Before an exam, the learner can read every mistake of the term in the order they were made.
