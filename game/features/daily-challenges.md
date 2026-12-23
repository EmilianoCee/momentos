# Feature: Daily challenges

```json feature
{
  "id": "daily-challenges",
  "title": "Daily challenges",
  "status": "built",
  "size": "M",
  "needs": [
    "xp-and-ranks"
  ],
  "files": [
    "game/daily.json",
    "scripts/quests.py",
    "scripts/game.py",
    "game/page/today.js"
  ]
}
```

## Purpose

Decide what to work on, so that the learner does not have to, and keep the days different from each other. Three ways of asking keep it varied: an ordinary question,
a twist that comes at a known idea from an unusual side, and a side quest that counts something over the day.

## What the learner sees

One question at check-in: how many minutes today. Then a card for each challenge, with an icon, one sentence that says what to do, how long it takes, and one button.
A card is ticked by itself when the evidence arrives.

## Rules

- Six places in this order: core, twist, side, core, core, twist. Each takes the next thing that fits the minutes left. The first is always dealt.
- Core: reviews that are due, then steps up on open topics of the course. Reviews take at most half the time.
- Twists and side quests: the one dealt longest ago comes first. None comes twice in a day.
- A question counts when it is answered without help and shows at least L1. It need not be right. One answer settles one question.
- A side quest counts by its measure, over that day only.
- What was dealt stays, however often the page is opened.

## Data

Reads `game/daily.json`. Writes one `checkin` line a day to `learner/game.jsonl`, with each challenge's `type`, and its `topic`, `kind` and `aim`, or its `goal`.
Old lines without a `type` are read as review, ground or climb.

## Steps

To add a type, follow "Which kind of change is it?" in [docs/game-framework.md](../../docs/game-framework.md). Most new types are one row:

1. A side quest needs `count`, `goal`, `supply`, `minutes` and a `line` that says `{goal}`.
2. A twist needs `kind`, `aim`, `pick`, `minutes`, a `line` that says `{topic}`, and an `ask` that Claude can follow without guessing.
3. To take one out, set `"retired": true`. Never delete a row that has been dealt.
4. To change how many of each are dealt, change `PLACES` in `scripts/quests.py`.

## Checks

- `python3 scripts/quests.py check` and `python3 scripts/quests.py selftest` pass.
- Deal nine days in a row on a copy, with `--today`. Every type that the record can support turns up.

## Done means

- A learner who reads only the card knows what to do.
- `game/CATALOGUE.md` lists the new type, after `python3 scripts/build.py`.
