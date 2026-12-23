# Feature: XP, ranks and the streak

```json feature
{
  "id": "xp-and-ranks",
  "title": "XP, ranks and the streak",
  "status": "built",
  "size": "M",
  "needs": [],
  "files": [
    "scripts/game.py",
    "docs/game.md"
  ]
}
```

## Purpose

Make steady work visible. A level moves rarely, and only when the evidence supports it. XP moves with every answer, so a day of hard
questions that did not raise a level still shows.

## What the learner sees

The rank in a circle, the XP bar toward the next rank, XP today and this week, and the streak in days. A message at the bottom right says what an
action just paid. "What paid lately" on Today names each answer and its reason.

## Rules

- Every point comes from a line of evidence, from a challenge that such lines completed, or from a graded sheet. The table is in [docs/game.md](../../docs/game.md).
- Doing an easy question again pays a quarter. A wrong answer to a hard question pays a tenth. Help halves an answer's pay, and a shown solution leaves a tenth.
- Rank r starts at 50·r·(r − 1) XP.
- The streak counts days with an answer given without help. One missed day is a rest day. It pays nothing.
- Badges pay nothing, so that a new badge never moves a rank.

## Data

Reads `learner/evidence.jsonl` and `learner/game.jsonl`. Writes nothing. The state has `rank`, `xp_today`, `xp_week`, `streak`, `calendar` and `recent`.

## Steps

To change what something pays:

1. Copy the record, and run `python3 scripts/game.py --dir <copy> status`. Note the XP and the rank.
2. Change the constant at the top of `scripts/game.py`, or the branch in `replay`.
3. Run `status` on the copy again. Say in the change how far the rank moved, because every past day is paid again.
4. Change the table in [docs/game.md](../../docs/game.md), and add a case to `cmd_selftest` in `scripts/game.py`.

## Checks

- `python3 scripts/game.py selftest` passes.
- The XP that `status` prints is the sum of what `recent` and the calendar add up to on a small made-up record.

## Done means

- The table in the docs and the constants in the code say the same.
- No XP is paid for a thing that no line of evidence supports.
