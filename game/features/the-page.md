# Feature: The page

```json feature
{
  "id": "the-page",
  "title": "The page",
  "status": "built",
  "size": "L",
  "needs": [
    "daily-challenges",
    "weekly-challenges",
    "badges",
    "boss-fights",
    "paper-sheets"
  ],
  "files": [
    "game.html",
    "game/page/core.js",
    "game/page/game.css",
    "docs/game-page.md",
    "scripts/test-page.js"
  ]
}
```

## Purpose

One place to open each day that says what to do next, and shows the climb as a landscape and not as a table.

## What the learner sees

Five views: Today, Practice, Bosses, Badges, Climb. Above them, always: rank, XP, the week, the streak, reviews due.

## Rules

- The page holds no rule and no number of its own.
- One colour for each quantity: XP blue, a boss's health orange, a level teal, time purple. Everything else is ink.
- Everything works from the keyboard. Nothing moves when the system asks for less motion.
- Text from a file or from a grade is never read as markup.

## Data

`GET /api/state`, as described in [docs/game-page.md](../../docs/game-page.md). A few choices are remembered in the browser: the minutes, the course, the theme, the running clock.

## Steps

1. To change a view, change its file in `game/page/`, and reload.
2. To add one, follow "How it works" in [docs/game-page.md](../../docs/game-page.md).
3. To show a new number, add it to `Game.state`, and to the page that describes the state. `scripts/check.py` compares the two.

## Checks

- `node scripts/test-page.js` and `python3 scripts/check.py game` pass.
- The list at the end of [docs/game-page.md](../../docs/game-page.md).

## Done means

- A learner who opens it for the first time knows what to press.
