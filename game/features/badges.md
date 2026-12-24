# Feature: Badges

```json feature
{
  "id": "badges",
  "title": "Badges",
  "status": "built",
  "size": "S",
  "needs": [
    "xp-and-ranks"
  ],
  "files": [
    "game/badges.json",
    "scripts/quests.py",
    "game/page/badges.js"
  ]
}
```

## Purpose

Mark what took months. XP counts everything. A badge says one particular thing: 25 topics in signals at L2, a whole past final with every point.

## What the learner sees

Disks like the ones that surveyors leave on a summit, in five families: areas of the map, exams and bosses, paper, craft, habit. Each has up to four tiers: Foothill, Ridge,
High camp, Summit. A triangle fills for each tier, with the date it was earned. Today shows the three that are closest.

## Rules

- **Areas.** Topics that reached L2 for the first time, for each area of the map. The "summits" count L4 in the same way.
- **100% on an exam.** "Perfect paper" is a whole past paper, sat in one go with the ladders closed, with every point. "Full marks" is a real exam with a score of 100% in the
  learner's profile. "Untouched" is a boss beaten with every point.
- A tier is dated by the day its number was reached. It is never taken back, also when a level is lost later.
- A badge pays no XP.

## Data

Reads `game/badges.json`, and the scores in the profile (`exams[].score`, in percent). Writes nothing. Because badges are worked out from the whole record, a badge
added today is dated in the past if it was earned in the past.

## Steps

1. Add a row with `family`, `count` and `tiers`. The first tier should be within reach in two weeks, and the last in a year or more.
2. For a new area of the map, add two rows: one that counts L2, and one that counts L4.
3. Run `python3 scripts/quests.py check`, and look at the disk: a name of more than 18 letters does not fit round the rim.

## Checks

- `python3 scripts/quests.py selftest` passes.
- `status` on a copy of the record shows the same XP before and after.

## Done means

- What it counts is plain from its one line.
- It cannot be earned by repeating something easy.
