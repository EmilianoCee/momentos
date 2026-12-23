# Feature: The route to the exam

```json feature
{
  "id": "route-to-the-exam",
  "title": "The route to the exam",
  "status": "planned",
  "order": 9,
  "size": "L",
  "needs": [
    "boss-fights",
    "daily-challenges"
  ],
  "files": [
    "scripts/game.py",
    "game/page/today.js",
    "game/page/bosses.js"
  ]
}
```

## Purpose

Answer "am I on time?" weeks before the exam and not the night before. From the date of an exam, the levels that are missing and the minutes that the learner really spends, work out how much of the wall should be down by now.

## What the learner sees

On the boss of an exam with a date: a thin line on its health bar at the place where it should stand today, and one sentence: "At your pace of 35 minutes a day, this wall is at half by 3 March. The exam is on 10 March." On
Today, for the next exam only, the same sentence under the range.

## Rules

- The work left: for each topic of the exam, the minutes for one question at each missing level (`MINUTES` in `scripts/quests.py`), times 2 because not every answer passes, plus 12 for a topic at L0.
- The pace: the mean of the minutes asked for at check-in over the last 14 days, days without one counted as 0. With fewer than three check-ins there is no pace, and the sentence says how many minutes a day it would take.
- The line on the bar is straight, from the health on the day the exam was added or 8 weeks before it, whichever is later, to 20% on the day itself.
- It never says "behind". It says what the pace gives, and what pace would do it.
- A finished exam has no route.

## Data

Reads the exam dates in the profile, the check-ins and the levels. Writes nothing. New in the state, on a boss with a date: `route: {due, ready_on, pace, needed, line}`: `ready_on` is the date when the pace brings it to
half, `needed` the minutes a day that would, and `line` the health it should have today.

## Steps

1. In `scripts/game.py`, add `route(rec, boss, log, today)`: plain arithmetic from the rules above. The health on a past day comes from replaying the evidence up to it: use `evaluate` in `scripts/learner.py` with that date.
2. Add it to each boss with a date in the future. Describe it in `docs/game-page.md`.
3. Draw the line on the health bar in `bosses.js`, and the sentence under it. On Today, only for the nearest exam.
4. Try it on a copy with an exam date set three weeks ahead, and again with one set in the past.

## Checks

- `python3 scripts/game.py selftest`: a record with one topic at L0 and a known pace gives the date that you work out by hand.
- With no check-ins, `ready_on` is `null` and `needed` is a number.

## Done means

- Changing the minutes at check-in for a week visibly moves the date.
