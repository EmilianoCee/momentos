# Feature: Bosses

```json feature
{
  "id": "boss-fights",
  "title": "Bosses",
  "status": "built",
  "size": "M",
  "needs": [
    "xp-and-ranks"
  ],
  "files": [
    "scripts/game.py",
    "game/page/bosses.js",
    ".claude/skills/play/SKILL.md"
  ]
}
```

## Purpose

Give each unit and each exam a face, and an end. The wall shows at a glance how much of the material is still standing, and which part.

## What the learner sees

A wall with a brick for each topic, the heaviest first. A brick wears down as the topic's level rises. At half health a button starts the fight: up to five unfamiliar problems, asked by
Claude, 10 minutes each.

## Rules

- Health is the assessed weight that is still short of target. Losing a level at a review heals the boss.
- It can be fought at half health. One fight a day, and it ends that day.
- A problem is worth 4 points: the level that the first answer showed. An answer after a hint scores nothing. 70% wins.
- A fight is ordinary evidence. It can raise a level, and it can cost one.
- The first win pays 40 XP a problem for a unit and 100 a problem for an exam.

## Data

Reads the levels and the weights of the curriculum. Writes a `fight` line with the topics that were dealt. The points come from that day's evidence.

## Steps

1. Which bosses exist is decided in `bosses` in `scripts/game.py`: units, the exams in the profile, and the kinds of exam in the newest term of the curriculum.
2. Which problems are dealt is decided in `Game.fight`: the heaviest topics that were not answered today, with those of the last fight at the back.
3. A change to either needs a case in `cmd_selftest`, and a line in [docs/game.md](../../docs/game.md).

## Checks

- `python3 scripts/game.py selftest` passes.
- The bricks of a wall that stand add up to its health, weighted, on a copy of a real record.

## Done means

- A learner can see from the wall which topic to work on next.
- Nobody but the program declares a win.
