# Feature: The result at once

```json feature
{
  "id": "result-at-once",
  "title": "The result at once",
  "status": "planned",
  "order": 2,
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
    "docs/game.md",
    "docs/game-page.md",
    "docs/sheets.md",
    ".claude/skills/grade/SKILL.md",
    ".claude/skills/sheet/SKILL.md"
  ]
}
```

## Purpose

Know within seconds whether you have it. A game answers at once. This one answers when an agent has read the scan, which can be hours later. Here the learner marks each part against the answer, and the page
calls the question won or lost. Judging your own work is worth learning too, and the grade that comes later shows how good your judgement was.

## What the learner sees

- On a practice sheet, the lock of a part opens a line under it: "The answer: ...", from its ladder, and four buttons: **right**, **slip**, **wrong step**, **nothing there**.
- After a wrong step, one more line: "Find the line, and go on from there in a new colour." The ladder below it is open, as it is now after a lock.
- When the last printed part is marked, the clock stops, and one line gives the result: "Won, 7.5 of 10 by your count, in 12:40 of 14:00. Last time: lost, 16:10." The tab of the question carries the same word. The next
  question is one press away. If the question ends with a twist, that comes first, without the clock.
- At the top of the sheet: "2 of 3 won, by your count."
- When the grade arrives it takes the place of the count, and one line says how the two compare: "You called 5 of 6 parts right." The same for the last 30 parts stands above "Your sheets".

## Rules

1. **What a mark means.** Right: every line follows, and the answer is the same. Slip: the method is right and something small is not, so at least half of the points. Wrong step: less than half. Nothing there: a blank.
2. **What it counts.** 1, 0.75, 0.25 and 0 times the points of the part. A question is won at 70% (`OWN`), as everywhere else. A part with a rung opened before its lock adds nothing to that, and the line says "with help".
3. **A mark is a claim, like the confidence.** It is not evidence. It moves no level, pays no XP, ticks no challenge, earns no badge and makes no rematch. Only the grade does.
4. **The grader is not told.** `briefing` does not hold the marks: a grader who has read them leans toward them.
5. A part can be marked once it is locked, and changed until the sheet has its grade. The newest mark counts. Once the sheet is handed in, every part counts as locked, as it does in `view`.
6. On a whole paper that has not been handed in, the answers stay shut and nothing can be marked. That also holds for one that was put away: it can still be sat.
7. A part whose ladder has no `answer` cannot be marked, and its question has no result before the grade. The page says so. Homework that is still open for credit has no `answer`. The twist is not marked: it is
   left out of the result, as it is left out of the score, and its 4 minutes are left out of the time.
8. **After the lock, a new colour.** What the learner adds once the answer is on the screen goes in a colour that the page does not have yet, and the grader leaves it out. Work after a cue or a hint, in whatever colour, counts as it does now.
9. The time is shown next to the result and never alone. For homework and discussions the page says "of the usual 18:00", since no time was printed. When the topic of a printed part is below L2, the time is
   shown with nothing to compare it with. Speed pays nothing.

## Data

One new line in `learner/game.jsonl`, written at each mark. Won, lost and the comparison with the grade are worked out, never written:

```json
{"type": "mark", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "part": "a", "mark": "slip"}
```

New in the state. On a part: `mark`, and `answer` from the lock on. On a question: `call: {won, points, of, helped, seconds, minutes, printed, last: {won, seconds}}`, or `null` until every printed part is marked. `minutes` is `null` when rule 9 says that there is nothing to compare with. `printed` is true for exams and quizzes, whose minutes come from the length of the paper, and
false for homework and discussions, whose minutes are the usual ones for that kind of task. On a graded sheet:
`called: {right, of}`. For the last 30 marked and graded parts: `eye: {right, of}`.

## Steps

1. In `scripts/gamebase.py`, add `MARKS = {"right": 1, "slip": 0.75, "wrong": 0.25, "blank": 0}`, and the line `mark` in `LINES`. It has no unique key: a later one replaces an earlier one.
2. In `sheets_of` in `scripts/sheet.py`, keep the newest mark on the part, and the seconds of the last try of the same question next to `last_own`.
3. Add `call(q)` in the same file, by rules 1, 2 and 7: a function of the question, with no other input. `view` has the record, and applies rule 9 to its `minutes`. Cases for the self-test: one part marked slip wins, right and wrong step out of equal points loses, a cue before the lock cannot
   win, a part with no mark gives `null`, and the twist changes nothing.
4. Add `agrees(p)`: whether the grade fell where the mark said. Right is every point, slip is from half up to all, wrong step is below half, and nothing there is a blank or no points. Add `eye(sheets)` with it.
5. In `view`, send `answer` for a part that is locked, unless `shut` is true there (a whole paper that was not handed in). Add the new fields. Two cases: no answer before the lock, and none on a whole paper that was put away.
6. In `scripts/game.py`, add `Game.mark(sheet, question, part, mark)` and `POST /api/mark`. The sheet may be open or handed in. Refuse a part that does not count as locked by rule 5, one with no `answer`, and any part of a
   whole paper that was not handed in: `Game.lock` lets those be locked.
7. Add a case that `briefing` holds no marks, and one that XP, levels, challenges and badges are the same with and without 20 marks.
8. In `desk.js`, show the four buttons where the confidence was, and move the focus to them. After the last mark, stop the clock, draw the line, and move the focus to the twist if there is one, or else to "Next question".
9. In `ladder_problems`, let a ladder say `credit_until`, a date. A part of such a ladder may lack its `solution` and its `answer`. Today that is refused, although `docs/sheets.md` says that such homework gets no solution. Say "no solution and no answer" there
   and in the `sheet` skill, which adds the two after that day.
10. In step 5 of the `grade` skill, add rule 8 of this page: leave out what was added after the lock. When the colours do not show which part that is, ask.
11. Describe the line in `docs/game.md`, the fields in `docs/game-page.md`, and the new step of the loop in `docs/sheets.md`. Write a decision record: a mark is a claim, and why it is in the log all the same. Change rule 1 of
   `docs/game-framework.md` and the first lines of `scripts/gamebase.py` to say so: no graded result in the log, and nothing that pays or moves a level reads a mark.

## Checks

- `python3 scripts/sheet.py selftest` and `python3 scripts/game.py selftest` pass, with the new cases.
- `python3 scripts/game.py --dir <copy> status` says the same before and after a sheet has been marked.
- What `/api/state` returns before a lock does not hold the answer. Search it for the text of one.

## Done means

- From the last lock to the word won or lost takes a few seconds, with nobody else involved.
- After five graded sheets, the learner can say how often their own call was right.
