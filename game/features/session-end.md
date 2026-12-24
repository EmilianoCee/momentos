# Feature: A session that ends

```json feature
{
  "id": "session-end",
  "title": "A session that ends",
  "status": "planned",
  "order": 3,
  "size": "M",
  "needs": [
    "play-button",
    "result-at-once"
  ],
  "files": [
    "scripts/gamebase.py",
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/desk.js",
    "docs/game.md",
    "docs/game-page.md"
  ]
}
```

## Purpose

Stop while it still goes well, and make the next start easy. Games leave out the last page on purpose. For a learner that costs more than it gives, because tired practice is worse practice
([docs/game-design.md](../../docs/game-design.md) has the numbers). So a session gets an end: the time is up, the result is there, and the first question of next time has a name.

## What the learner sees

A panel under the result of a question, never while one is being worked:

- **When the time is up,** or the sheet is finished: "That is your 25 minutes. 2 of 3 won." Then the best of it: "SP23 MT Q7, all of it on your own." Then: "Next time starts with SP20 MT Q3, 9 minutes." The buttons: "Hand it in"
  and, when a question is left, "Carry on".
- **After two lost questions in a row:** "Two lost in a row. Take ten minutes, then decide." The buttons: "Hand in what I have" and "Carry on".

## Rules

1. The panel comes when a question has just been settled: every printed part has its mark, or is locked when it cannot be marked. A question with a part that cannot be marked is neither won nor lost. One of these must be true, and when more than one is, the first of them counts: no question is left
   (`last`), the clock of the sheet has reached the minutes that were asked for (`time`), or the two questions that were settled last were both lost (`losses`).
2. Once a sheet for the time, and once for the two losses. "Carry on" puts it away. Never on a whole paper.
3. It advises. It closes nothing, hands nothing in, and hides no button.
4. The best of it is the won question with the most points, or else the part marked right with the most points. When there is neither, that sentence is left out. It never praises.
5. The next question is the best one on the shelf that is not on this sheet and that fits the minutes that were asked for. The best has the highest score in `weighed`, and a tie goes by name. Handing in writes it down, and the
   next Play begins with it if it can still be dealt and fits the length chosen then. After 14 days it is forgotten.
   On a ranked sheet the next question is the first of the next [ranked](ranked.md) sheet of that length, and nothing is written down: its order is fixed already.
6. It names the paper, the number and the minutes, and not the topic: a topic is a hint.
7. It pays nothing, and stopping costs nothing. On a ranked sheet with a question left, a part that is handed in blank counts as 0 points. So there the first button is "Stop for today": it stops the clock and leaves the sheet open.

## Data

One new line in `learner/game.jsonl`, written by the hand-in, at most one for each sheet:

```json
{"type": "next", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "opens": "EECS 127 SP20 MT Q3"}
```

New in the state, on an open sheet that is not a whole paper: `end: {why, won, lost, seconds, minutes, best: {question, label}, next: {question, minutes}}`, or `null`. `why` is `time`, `losses` or `last`, and `minutes` is what was asked for. The browser remembers which panels were put
away, in its own storage, as it does for the clock.

## Steps

1. In `scripts/gamebase.py`, add `next` to `LINES`, unique for a sheet. The field is `opens` and not `question`, because `read_log` refuses a `question` that is not on the sheet of the line. It is checked as a line of
   text only: a paper can leave the pool later. The course is the one of the sheet.
2. In `deal` in `scripts/sheet.py` and in `Standing.deal` in `scripts/ranked.py`, write `asked` on the line of the sheet: the minutes that were asked for. Not on a whole paper. The `minutes` of a sheet are the sum of its questions with their twists, so 25 can become 35. `sheets_of` keeps
   `asked`, and an older sheet without it uses its `minutes`. `sheets_of` also keeps the order in which the questions were settled.
3. Add `ending(s)`: `None`, or the reason and the counts, by rules 1, 2 and 4. Cases: under the time with one loss gives none, two losses give `losses`, two losses and the time give `time`, the last question gives `last`, and an exam
   gives none.
4. Add `upcoming(rec, course, sheets, log, folder, minutes)`: the newest `next` line of the course, if it is at most 14 days old, on no later sheet, still in `weighed`, and fits. Otherwise the best on the shelf by rule 5.
5. Give `choose` a `first=None`: a question that is picked before all others, if it takes at most 1.1 times the minutes, as every other pick does. `Game.play` passes `upcoming` to it.
6. In `Game.hand_in`, write the `next` line for a practice sheet, unless the shelf is empty. A whole paper and a ranked sheet write none.
7. Add `end` to `view`, and draw the panel in `desk.js` under the line of the result. The focus goes to its first button.
8. Describe the line in `docs/game.md`, and the field in `docs/game-page.md`.

## Checks

- `python3 scripts/sheet.py selftest` passes, with the new cases.
- On a copy of the record: hand in a sheet, start the program again with `--today` one day later, and press Play. Question 1 is the one that the panel named.

## Done means

- A learner who follows the panel stops within one question of the time they chose.
- The next day begins with no choice to make.
