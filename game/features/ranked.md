# Feature: Ranked

```json feature
{
  "id": "ranked",
  "title": "Ranked",
  "status": "decide",
  "size": "L",
  "needs": [
    "play-button",
    "result-at-once"
  ],
  "files": [
    "scripts/gamebase.py",
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/today.js",
    "game/page/practice.js",
    "game/page/desk.js",
    "game/page/bosses.js",
    "docs/game.md",
    "docs/game-page.md"
  ]
}
```

## Purpose

One number that moves after every question and means something outside the game: the points you would get on a past final today. XP only grows, so it says how much was done. Levels move seldom. A boss shows what
is missing. None of them answers "am I better than last week?".

## What the learner sees

A second kind of sheet next to the normal one. **Normal** is what there is now: any help, nothing at stake. **Ranked** has no ladder before the lock, takes its questions from past exams, and moves the number. After each question:
"38, up 2, by your count", and later the same with the grade. The first five questions are the placement: until then there is no number. Next to it stands the best tier of the season. The season
ends on the day of the final, and the number then stands beside the real score.

## Rules

The question for the learner: **may the number go down where you can see it?**

- **A. Yes, and the tier with it,** as in most ranked games. It has the strongest pull, and the last line has a price: people protect a rating by not playing.
- **B. The number moves both ways, and the best tier reached stays until the season ends.** It is as honest as A, and a bad evening costs nothing that was won. This is the recommendation.
- **C. No rating.** Levels, bosses and whole papers already say where the learner stands. Nothing to build.

For A and B:

1. The number is 100 × **met** × **form**. Met is the share of the final's weight (`concept_weight` with "FINAL") on topics at L1 or higher that have a graded answer: a self-rating alone does not count. Form is the share of
   the points earned on ranked questions with no help: a mean in which a question counts its points, times 0.9 for each ranked question after it. So the number grows with new topics, and with doing better on the old ones.
2. No number before five graded ranked questions. Beside it stands "give or take": 100 × met × √(Σ w²(x − form)²) / Σ w, where x is the share earned on a question and w its weight in the form.
3. A ranked sheet draws from past exams, by the weight of their topics among those that the learner has met, and not by what the learner needs. Practice goes to the weak spots, so it would give a number that is too low. It
   takes as many questions as fit 15, 25 or 50 minutes, the lengths of the Play button.
4. A ranked question that was started (a lock, or 60 seconds on its clock) and then put away counts as 0. A blank part counts as 0.
5. The learner's own marks move the number at once. It is then labelled "by your count", and the grade replaces it. A question whose ladder has no `answer` moves it only with the grade.
6. Four tiers, named as the badge tiers are: Foothill below 40, Ridge from 40, High camp from 65, Summit from 85.
7. After two lost ranked questions in a row, ranked is closed until the next day. Normal sheets stay open. Winning it back while tired is the habit that this feature must not teach.
8. No decay for days away. The number and the tier change no level and pay no XP. The answers themselves are ordinary evidence: they move levels, pay XP and can come back as a rematch, like any other.

## Data

`mode` on a `sheet` line gets the value `ranked`. Nothing else is written: the number, its change, the best tier and the season are worked out from the evidence and the log. New in the state: `ranked: {number, give, change, by, tier, best, placed, closed, until}`, or
`null` for a course with no past exams.

## Steps

For A or B, once one is chosen:

1. Add `ranked` to `SHEET_MODES` in `scripts/gamebase.py`. Go through every place that tests `mode`: `view` keeps the rungs shut until the part is locked, `twist_for` adds nothing, and `Game.open_rung` refuses a rung before the lock.
2. In `scripts/sheet.py`, add the deal of a ranked sheet by rule 3: a draw from exam questions that are not kept unseen and not seen in 30 days. Its seed is the course and the number of ranked questions dealt so far, so the
   next ones are known: `next --ranked` lists them, and their ladders can be written in time.
3. Let `Game.deal_sheet` and `POST /api/sheet` take `mode: "ranked"` with `minutes`.
4. In `scripts/game.py`, add `form(rows)` and `rating(rec, course, sheets)` as plain functions. Five questions of equal points with the shares 0.4, 0.6, 0.5, 0.8 and 0.7 give a form of 0.617, and with met at 1 the number
   61.7, give or take 6.2. A sixth with every point gives a form of 0.698.
5. Add rule 4 to the rows, and rule 7 to the deal. Add cases for each to the self-test.
6. Add `ranked` to the state, and describe it in `docs/game-page.md` and `docs/game.md`.
7. Draw it: the choice beside the Play button, the change in the line of the result, the number on the boss of the final. A change is said in words and by a sign, not by red and green.
8. Write a decision record that says how this fits "Losing XP or badges" in `docs/game-framework.md`.

## Checks

- `python3 scripts/game.py selftest` passes, with the numbers of step 4.
- Normal sheets, however many and however bad, leave the form where it is. They can only raise what was met.
- After each whole paper, write its share next to the number of the day before. After three papers the two should agree within about ten points. When they do not, find out why before the number is trusted.

## Done means

- The learner can say in one sentence what the number means, and what would raise it.
