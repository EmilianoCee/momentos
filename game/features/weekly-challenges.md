# Feature: Weekly challenges

```json feature
{
  "id": "weekly-challenges",
  "title": "Weekly challenges",
  "status": "built",
  "size": "S",
  "needs": [
    "xp-and-ranks"
  ],
  "files": [
    "game/weekly.json",
    "scripts/quests.py",
    "scripts/game.py",
    "game/page/today.js"
  ]
}
```

## Purpose

Give the week a shape that a day cannot. A daily challenge says what to do now. The three weekly ones say what kind of week it should be: one about progress, one about
how you work, and one about turning up.

## What the learner sees

Three rows beside the day's cards, each with a ring that fills, a sentence, and how far it has got.

## Rules

- The first check-in of a week deals one from each group: progress, craft, habit. A later check-in fills a group that has none yet.
- Within a group, the one dealt longest ago comes first, if the record can supply it and enough days are left.
- The goal is cut down to what the record can give, never below the least in the row.
- Only what happens after it was dealt counts. The week ends on Sunday.
- Each pays 60 XP, and all three pay 60 more.

## Data

Reads `game/weekly.json`. Writes one `weekly` line for each, with its `challenge` and `goal`. A week holds each id once.

## Steps

1. Add a row with `count`, `goal` as `[least, most]`, a `supply`, and a `line` that says `{goal}`.
2. Add `needs_days` when it cannot be done in a day.
3. Run `python3 scripts/quests.py check`, then deal a week on a copy.

## Checks

- `python3 scripts/quests.py selftest` passes.
- On a copy, a Saturday check-in does not deal a challenge that needs four days.

## Done means

- The goal can be reached by someone who works about 40 minutes on five days.
- It asks for something that the daily challenges do not already ask for.
