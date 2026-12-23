# Feature: The week in review

```json feature
{
  "id": "week-in-review",
  "title": "The week in review",
  "status": "planned",
  "order": 10,
  "size": "M",
  "needs": [
    "weekly-challenges",
    "paper-sheets"
  ],
  "files": [
    "scripts/game.py",
    "game/page/climb.js"
  ]
}
```

## Purpose

Look back once a week, for two minutes. What moved, what broke, and what the best answer was.

## What the learner sees

At `#climb/2027-W04`, and from a link on Today on Sundays and Mondays: the levels gained and lost by name, the sheets with their share, the three weekly challenges, the hours on the clock, the mistakes that were closed and those that are open. At
the end, one question that the learner answers for themself, on paper: "What would you do differently next week?" It is not recorded.

## Rules

- Everything is worked out for any past week, from the same facts. Nothing is written when a week ends.
- It lists at most five things under each heading, the largest first.
- No grade for the week, and no comparison with another week beyond the numbers side by side.

## Data

`GET /api/week?week=2027-W04` returns `{week, from, to, levels: [{topic, title, from, to}], sheets, challenges, seconds, closed, open}`. Reads the evidence and the log. Writes nothing.

## Steps

1. In `scripts/game.py`, add `week_review(self, week)`. The levels on two dates come from evaluating the evidence up to each.
2. Add the address to `do_GET`, and refuse a week that is not of the form `YYYY-Www` or lies in the future.
3. In `climb.js`, draw it when the address after the slash is a week, with links to the week before and after. Click a week in the calendar to open it.
4. Describe it in `docs/game-page.md`.

## Checks

- `python3 scripts/game.py selftest`: a made-up week with one level gained and one lost lists both.
- The hours add up to the laps of that week.

## Done means

- It fits on one screen of a laptop.
