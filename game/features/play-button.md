# Feature: The Play button

```json feature
{
  "id": "play-button",
  "title": "The Play button",
  "status": "planned",
  "order": 1,
  "size": "M",
  "needs": [
    "paper-sheets",
    "ladders",
    "the-page"
  ],
  "files": [
    "Play.command",
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/today.js",
    "game/page/desk.js",
    "docs/game-page.md",
    ".claude/skills/sheet/SKILL.md",
    "README.md"
  ]
}
```

## Purpose

Start with one click. Today the first question is a terminal command, a check-in and three choices away. After this, a double click opens the game, and one button puts a question on the
screen, with its ladder ready and the clock running.

## What the learner sees

- In the folder of the repo, a file `Play.command`. A double click opens the game in the browser. When it is running already, the same double click brings its page back. A Terminal window stays open
  behind it: closing that one stops the game.
- At the top of Today, above the range, one large button, also on the key P. Beside it, three lengths, 15, 25 and 50 minutes, and the kind, Normal or Ranked. What was used last is kept. It starts at 25 minutes, Normal.
- With no sheet open it says "Play", and under it "25 minutes of EECS 127". With one open it says "Go on", and under it "question 2 of 3, 12:40 used": the question whose clock runs, or else the first one
  with a part that is not locked. The press opens that one.
- After the press, the desk is on question 1 with the clock running. Above its parts stands one line: "First two minutes: write what is given, what is asked, and the name of the method." The line goes away
  with the first lock or rung.
- Under the button: "6 questions are ready." With fewer than three ready, also the words to copy for Claude: "fill the shelf for EECS 127". With Ranked chosen, it says what the panel of Ranked says for that length: how many questions, how many minutes, and how many
  results can be seen at once.

## Rules

1. A question is **ready** when practice could deal it today and every part of it has an `answer` in its ladder. All the ready questions together are the **shelf**.
2. Play deals a practice sheet by the same weights as Practice, from the shelf alone. When the shelf cannot fill half of the minutes, it deals from everything, as Practice does.
3. If the day has no check-in yet, the same press makes one, with the minutes of the last check-in, or 30. The sheet is worked out first: when there is nothing to deal, nothing is written.
4. One press, one sheet. With a sheet open, the button goes to it and deals nothing. A sheet that waits for its grade does not stand in the way.
5. A question that was never touched is free again as soon as its sheet is put away. Never touched means: no rung, no lock, and less than 60 seconds on its clock, because Play starts the clock by itself. Today every
   question of the sheet waits 30 days, and one wrong press would use up good questions.
6. Pressing Play pays nothing.
7. With Ranked chosen, the press deals a ranked sheet of that length, by the rules of [Ranked](ranked.md). When Ranked is not open, the choice cannot be made, and the page says why: `Game.ranked.why(state)`.

## Data

No new line in the log: a press writes a `checkin` line when the day has none, and a `sheet` line. New in the state: `stock.shelf: {questions, minutes}`. New address: `POST /api/play` with `minutes` and `mode`. The page adds the course, as it does to every
request.

`python3 scripts/sheet.py next --course "EECS 127" --count 6` prints, as JSON, the questions with the highest score in `weighed` that are not on the shelf, each in the shape that `show` uses. A deal also looks at the time and at the mix, so it may take them in another order.

## Steps

1. In `scripts/sheet.py`, take the part of `choose` that scores the questions out into `weighed(rec, course, sheets, folder, sorts, focus, spin)`. It returns the list of `[score, name]`. The picking stays in `choose`. Before and
   after, print the deals of nine days for two courses: they must be the same.
2. `last_seen` in `scripts/ranked.py` leaves out a question that was never started (`started` in `scripts/sheet.py`) on a sheet that was put away. Move it to `scripts/sheet.py`, let both files use it, and use it for `seen` in `weighed`. Add a case to the self-test.
3. Add `shelf(rec, course, sheets, folder)`: the names in `weighed` whose ladder has an `answer` for every part. Add `ready=False` to `choose` and `deal`. When it is true, only the shelf is used, and if what was picked
   takes less than half of the minutes, choose again without it.
4. Add `shelf` to `stock`, and describe it in `docs/game-page.md`.
5. Add the command `next`. `Standing.to_write` in `scripts/ranked.py` does the same for ranked questions: it makes a sheet that is in no log, and gives it to `briefing`.
6. In the `sheet` skill, add "fill the shelf": run `next`, and write each ladder by its steps 5 to 9, the first one first. At most six at a time, because each one is solved, and checked by a script.
7. In `scripts/game.py`, add `Game.play(minutes, course, mode)` by rules 2, 3, 4 and 7, and the address. Cases for the self-test: a first press writes a check-in and a sheet, a press with a sheet open writes nothing,
   and a course with nothing to deal writes nothing.
8. In `cmd_play`, when the port is taken, ask `http://127.0.0.1:PORT/api/state` with `urllib.request`, for one second at most. If the answer is JSON with a `stamp`, open the page and stop. Otherwise, stop with the message that is
   there now.
9. Write `Play.command`, and make it executable with `chmod +x`: the line `#!/bin/bash`, then `cd "$(dirname "$0")" && exec python3 scripts/game.py play`.
10. In `desk.js`, add `Game.goOn(s)`: it finds the question of an open sheet by the words above, turns to it and starts its clock. When every part is locked, it turns to the last question, where the work is handed in, and starts no
    clock. Draw the line of the first two minutes.
11. In `today.js`, draw the button and the lengths. After either press, go to the desk and call `Game.goOn`.
12. In `README.md`, under "Make it a game", name the file next to the command.

## Checks

- `python3 scripts/sheet.py selftest` and `python3 scripts/game.py selftest` pass, with the new cases.
- On a copy of the record, two double clicks give one program and one page in front.
- `python3 scripts/game.py --dir <copy> status` shows the same XP as before the change.

## Done means

- From a closed browser to a running clock on a question takes one double click and one press.
- With an empty shelf the button still deals a sheet, and the page says what to ask Claude for.
