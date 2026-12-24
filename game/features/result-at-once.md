# Feature: The result at once

```json feature
{
  "id": "result-at-once",
  "title": "The result at once",
  "status": "built",
  "size": "M",
  "needs": [
    "paper-sheets",
    "ladders",
    "grading-scans"
  ],
  "files": [
    "scripts/gamebase.py",
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/desk.js",
    "game/page/practice.js",
    ".claude/skills/grade/SKILL.md",
    ".claude/skills/sheet/SKILL.md"
  ]
}
```

## Purpose

Know within seconds whether you have it. A game answers at once. A grade comes when an agent has read the scan, which can be hours later. Here the learner marks each part against the answer, and the page
calls the question won or lost. Judging your own work is worth learning too, and the grade that comes later shows how good your judgement was.

## What the learner sees

- The lock of a part opens a line under it: "The answer: ...", from its ladder, and four buttons: **right**, **slip**, **wrong step**, **nothing there**.
- After a slip, one more line: "Find it before you go on." After a wrong step: "Find the line, and go on from there in a new colour." The ladder is open now, as after every lock.
- The lock of the last printed part stops the clock: marking is not timed.
- The mark of the last printed part gives the result: "Won, 7.5 of 10 points by your count. In 12:40 of 14:00. Last time: lost, 16:10." The tab of the question carries the same word. "Next question" is one press away, and starts its clock if this one was timed. After the last
  question the button says "Hand it in". Looking back at a finished question lets the clock wait.
- At the top of the sheet: "2 of 3 questions won, by your count."
- When the grade arrives it takes the place of the count, and one line says how the two compare: "You marked 5 of 6 parts as the grade did." The same for the last 30 parts stands above "Your sheets".

## Rules

1. **What a mark means.** Right: every line follows, and the answer is the same. Slip: the method is right and something small is not, so at least half of the points. Wrong step: less than half. Nothing there: a blank.
2. **What it counts.** 1, 0.75, 0.25 and 0 times the points of the part (`MARKS`). A question is won at 70% (`OWN`), as everywhere else. A part with a rung opened before its lock adds nothing, and the line says "with help".
3. **A mark is a claim, like the confidence.** It moves no level, pays no XP, ticks no challenge, earns no badge and makes no rematch. Only the grade does. The result that is shown at once and the [ranked number](ranked.md) use it, until the grade is there. The reasons are in
   [decision 0020](../../docs/decisions/0020-the-learners-own-mark-is-a-claim.md).
4. **The grader is not told.** `briefing` does not hold the marks: a grader who has read them leans toward them.
5. A part can be marked once it is locked, and changed until it has its grade. The newest mark counts. Once the sheet is handed in, every part counts as locked. When some parts of a question have their grade and others do not, the result uses the grade where there is one.
6. On a whole paper that has not been handed in, the answers stay shut and nothing can be marked. That also holds for one that was put away: it can still be sat.
7. A part whose ladder has no `answer` cannot be marked, and its question has no result before the grade. The page says so. Homework that is still open for credit has no `answer` (`credit_until`, in [docs/sheets.md](../../docs/sheets.md)). The twist is not
   marked: it is left out of the result, as it is left out of the score, and its minutes are left out of the time.
8. **After the lock, a new colour.** What the learner adds once the answer is on the screen goes in a colour that the page does not have yet, and the grader leaves it out. Work after a cue or a hint, in whatever colour, counts as before.
9. The time stands next to the result and never alone. For homework and discussions the page says "of the usual 18:00", since no time was printed. When the topic of a printed part is below L2, the time is shown with nothing to compare it with.
   Speed pays nothing.

## Data

One line in `learner/game.jsonl` for each mark. Won, lost and the comparison with the grade are worked out, never written:

```json
{"type": "mark", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "part": "a", "mark": "slip"}
```

The state has, on a part: `mark`, and `answer` from the lock on. On a question: `call`. On a graded sheet: `called`. For the last 30 marked and graded parts: `eye`. They are described in [docs/game-page.md](../../docs/game-page.md).

## Steps

1. What a mark is worth is `MARKS` in `scripts/gamebase.py`. A new kind of mark also needs a range in `agrees`, and a button in `MARKS` of `desk.js`.
2. What a question comes to is `call` in `scripts/sheet.py`: a function of the question and of nothing else. Change it there, and add a case to the self-test with the points worked out by hand.
3. When the answer leaves the server is decided in one line of `view`, the field `answer`. Two cases guard it: none before the lock, and none on a whole paper that was put away.
4. What can be marked is decided in `Game.mark` in `scripts/game.py`. Its messages are read by the learner.
5. Where the focus goes after a lock or a mark is `onward` in `desk.js`: the marks of this part, then the next part, then the result.
6. If anything new wants to read a mark, read decision 0020 first.

## Checks

- `python3 scripts/sheet.py selftest` and `python3 scripts/game.py selftest` pass. One case works out the scoreboard with and without twenty marks.
- `python3 scripts/game.py --dir <copy> status` shows the same XP before and after a sheet has been marked.
- What `/api/state` returns before a lock does not hold the answer. Search it for the text of one.
- With the keyboard only: T, then Tab to a lock, Enter, and Enter again on "right". The focus moves on by itself.

## Done means

- From the last lock to the word won or lost takes a few seconds, with nobody else involved.
- After five graded sheets, the learner can say how often their own mark was right.
