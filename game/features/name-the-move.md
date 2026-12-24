# Feature: Name the move

```json feature
{
  "id": "name-the-move",
  "title": "Name the move",
  "status": "planned",
  "order": 5,
  "size": "M",
  "needs": [
    "ladders",
    "daily-challenges"
  ],
  "files": [
    "scripts/sheet.py",
    "scripts/game.py",
    "scripts/gamebase.py",
    "game/daily.json",
    "game/page/today.js"
  ]
}
```

## Purpose

Train the first ten seconds of a problem. In an exam, much of the time goes on deciding which method a question wants. This drill shows a real question and asks only that: which move
comes first?

## What the learner sees

A side quest, "Read the terrain": five questions in a row. Each shows the printed question, one part of it named, and four moves to choose from. After the choice: right or not, and the cue. At the end:
how many of five, and the time for each.

## Rules

- The four moves are the `move` of the part's own ladder and three others from ladders of the same course, on other topics. The program picks them from a seed.
- Only parts that have a ladder, and that the learner has not been graded on in the last 30 days. Never a part from a paper that is kept unseen.
- An answer is evidence of kind `recall`, at L1, on the part's topic: it shows that the learner recognizes it, and nothing more. It cannot raise a topic past L1, and cannot lower one.
- A round is five parts. It takes about 6 minutes. One round a day.
- A move chosen after more than 60 seconds counts as answered, and is marked as slow on the page. Time never changes the evidence.

## Data

A new line in `learner/game.jsonl`, written when the round starts:

```json
{"type": "moves", "date": "2027-01-20", "id": "moves-2027-01-20-1", "course": "EECS 127", "seed": 81733, "parts": [{"question": "EECS 127 SP20 MT Q3", "part": "a", "topic": "pca"}]}
```

Each answer is a line of evidence with `"by": "drill:move"`, `"session"` set to the round's id, and `item` set to the part.

## Steps

1. In `scripts/gamebase.py`, add `moves` to `LINES`: the id is unique, one a day, five parts at most, each a known topic.
2. In `scripts/sheet.py`, add `deal_moves(rec, sheets, folder, course, seed)`: the parts that qualify, by the rules above. It gives nothing when fewer than eight different moves are written for the course.
3. In the same file, add `move_options(folder, course, entry, n)`: the four moves for the nth part, in an order set by the seed, and which one is right. The right one is never sent to the page
   before the answer.
4. In `scripts/game.py`, add `Game.start_moves(course)` and `Game.answer_move(choice, confidence)`. Follow `Game.drill` and `Game.answer`: write the log line first, and the evidence through the same call.
5. Make sure that a `recall` answer at L1 cannot lower a level: read the rules in `docs/levels.md`, and add a case to the self-test of `scripts/learner.py`.
6. Add `moves` to the state: the open round, with the question's pictures, the options, and how far it has got. Describe it in `docs/game-page.md`.
7. Add the endpoints `/api/moves` and `/api/move`. Draw the round in `today.js`, where the drill is drawn. The options are on the keys A to D.
8. Add the supply `moves` to `SUPPLIES` (how many parts qualify), and a side quest to `game/daily.json` that counts `answers` with `by` "drill". If it should count only these, give `answers` the value "move" for `by`, and
   say so in its docstring.

## Checks

- `python3 scripts/game.py selftest`: a round of five gives five lines of evidence, a second round on the same day is refused, and the options are the same each time the round is read.
- The state holds four options and does not say which is right.

## Done means

- A round can be played with the keyboard alone in under six minutes.
- The cue is shown after every choice, right or wrong.
