# Feature: The Play button

```json feature
{
  "id": "play-button",
  "title": "The Play button",
  "status": "built",
  "size": "M",
  "needs": [
    "paper-sheets",
    "ladders",
    "the-page"
  ],
  "files": [
    "Play.command",
    "scripts/sheet.py",
    "scripts/ranked.py",
    "scripts/game.py",
    "game/page/today.js",
    "game/page/desk.js",
    "game/page/ranked.js",
    "docs/game-page.md",
    "docs/sheets.md",
    ".claude/skills/sheet/SKILL.md",
    "README.md"
  ]
}
```

## Purpose

Start with one click. Without it, the first question is a terminal command, a check-in and three choices away. With it, a double click opens the game, and one button puts a question on the
screen, with its ladder ready and the clock running.

## What the learner sees

- In the folder of the repo, a file `Play.command`. A double click opens the game in the browser. When it is running already, the same double click opens its page again, and starts nothing new. A Terminal window stays open
  behind the game: closing that one stops it.
- At the top of Today, above the range, one large button, also on the key P. Beside it, three lengths, 15, 25 and 50 minutes, and the kind, Normal or Ranked. What was used last is kept. It starts at 25 minutes, Normal.
- With no sheet open it says "Play", and under it "25 minutes of EECS 127". With one open it says "Go on", and under it "question 2 of 3, 12:40 used": the question that is next, and the time
  on the whole sheet. The press opens that question.
- After the press, the desk is on question 1 with the clock running. Above its parts stands one line: "First two minutes: write what is given, what is asked, and the name of the method." The line goes away
  with the first lock or rung. It stands on every open sheet, also on one that Practice dealt.
- Under the button: "6 questions are ready." With fewer than three ready, also the words to copy for Claude: "fill the shelf for EECS 127". With Ranked chosen, it says what the panel of Ranked says for that length: how many questions, how many minutes, and how many
  results can be seen at once.

## Rules

1. A question is **ready** when practice could deal it today and every part of it has an `answer` in its ladder. All the ready questions together are the **shelf**.
2. Play deals a practice sheet by the same weights as Practice, from the shelf alone. When the shelf cannot fill half of the minutes, it deals from everything, as Practice does.
3. If the day has no check-in yet, the same press makes one, with the minutes of the last check-in, or 30. The sheet is worked out first: when there is nothing to deal, nothing is written.
4. One press, one sheet. With a sheet open, the button goes to it and deals nothing. A sheet that waits for its grade does not stand in the way.
5. A question that was never touched is free again as soon as its sheet is put away. Never touched means: no rung, no lock, and less than 60 seconds on its clock, because Play starts the clock by itself. Otherwise every
   question of the sheet would wait 30 days, and one wrong press would use up good questions.
6. Pressing Play pays nothing.
7. With Ranked chosen, the press deals a ranked sheet of that length, by the rules of [Ranked](ranked.md). When Ranked is not open, the choice cannot be made, and the page says why: `Game.ranked.why(state)`.
8. **Which question of an open sheet is next:** the one whose clock runs, or else the first with a printed part that is not locked, or else the first whose twist is left. A twist may be skipped, so it does not call the learner back. When every answer is locked, the press leads to the last question, where the
   work is handed in, and starts no clock.
9. A clock that was left on a sheet that is closed is dropped. One that ran for more than four hours is not counted, and the page says so.

## Data

No new line in the log: a press writes a `checkin` line when the day has none, and a `sheet` line. In the state: `stock.shelf: {questions, minutes}`. The address: `POST /api/play` with `minutes` and `mode`. The page adds the course, as it does to every
request, and remembers the minutes and the kind in the browser.

`python3 scripts/sheet.py next --course "EECS 127" --count 6` prints, as JSON, the questions with the highest score in `weighed` that are not on the shelf, each in the shape that `show` uses. A deal also looks at the time and at the mix, so it may take them in another order.

## Steps

1. The score of a question is `weighed` in `scripts/sheet.py`, and which of them make a sheet is `choose`. Practice uses both. Print the deals of nine days for two courses before and after a change, and compare.
2. What is on the shelf is `shelf`, by `answers_ready`. The deal of Play, `stock.shelf` and the command `next` use the first, and the draw of Ranked uses the second.
3. When a question counts as touched is `started`, with `TOUCHED`. `last_seen` uses it for Practice and for Ranked.
4. The press is `Game.play` in `scripts/game.py`. It works out the sheet first, so that nothing is written when there is nothing to deal. What a press does belongs there, not in the page.
5. What happens when the port is taken is in `cmd_play`. `a_game_answers` asks the program on that port, for one second at most, whether it is a game.
6. Which question is next is `goingOn` in `game/page/desk.js`. `Game.goOn` turns to it and starts its clock, and `Game.underway` tells Today which one it is.
7. The lengths are `LENGTHS` in `game/page/today.js`. Ranked works out a deal for each length in `LENGTHS` in `scripts/ranked.py`: keep the two alike.

## Checks

- `python3 scripts/sheet.py selftest` and `python3 scripts/game.py selftest` pass.
- On a copy of the record, two double clicks give one program and one page in front.
- `python3 scripts/game.py --dir <copy> status` shows the same XP before and after a press.
- In the browser, one press of P gives a running clock, P held down gives one sheet, and after a skipped twist "Go on" names the question after it.

## Done means

- From a closed browser to a running clock on a question takes one double click and one press.
- With an empty shelf the button still deals a sheet, and the page says what to ask Claude for.
