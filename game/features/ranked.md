# Feature: Ranked

```json feature
{
  "id": "ranked",
  "title": "Ranked",
  "status": "built",
  "size": "L",
  "needs": [
    "paper-sheets",
    "result-at-once"
  ],
  "files": [
    "scripts/ranked.py",
    "scripts/gamebase.py",
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/ranked.js",
    "game/page/practice.js",
    "game/page/desk.js",
    "game/page/today.js",
    "game/page/bosses.js",
    ".claude/skills/sheet/SKILL.md"
  ]
}
```

## Purpose

One number that moves after every question and means something outside the game: the points out of 100 that you would earn on a past final today. XP only grows, so it says how much was done. Levels move seldom. A boss shows what is missing. None of them answers
"am I better than last week?".

## What the learner sees

- **In Practice, a switch: Normal or Ranked.** Normal is any past question, any help, and nothing at stake.
- **The panel of Ranked** has the number, "give or take 7", the tier with the way to the next one, the best tier, and a line that shows the number over the season. The solid part is graded. The dotted end is the learner's own count. Beside it stands what the number is
  made of: met, form, and the pace, which does not count.
- **Three lengths,** 15, 25 and 50 minutes. The page says what each would deal, and how many of its results can be seen at once.
- **On the desk,** a ranked question shows no cue, hint or solution before the lock. Above it: "At stake: up 3.7 with every point, down 10 with none. Your number stays at 8.7 of 12 points." After the marks: "Won, 10 of 12 points. 58.4, up 1.4, by your count."
- **What raises it:** the heaviest topics that have not been met yet, with what each would add. The last ten ranked questions, with what each one did.
- **Is the number true?** Each whole paper that was sat, next to the number of the day before.
- The number also stands on Today, and on the wall of the final.
- Before it is open: how many questions can come, and the shortest way in.

## Rules

The learner was asked on 2026-12-23. The number may go down, the best tier may not. It moves at once, by the learner's own marks. The options and the reasons are in [decision 0021](../../docs/decisions/0021-a-ranked-number-may-go-down.md).

1. **The number is 100 × met × form.**
   - *Met* is the share of what past exams asked, the newer ones counting more, that is on topics with at least one graded answer that showed L1 or more. The weight of a topic is the one that `exam-prep` uses for a final (`concept_weight` with
     "FINAL"): it counts the questions of every past exam, midterms and quizzes too, and not their points. A self-rating does not count.
   - *Form* is the share of the points earned on ranked questions with no help. Each question counts by its points, times 0.9 for every ranked question after it. So the last ten make up about two thirds of it.
   - A topic that was not met counts as 0. So there are two ways up: meet a topic, or do better on the old ones.
2. **Give or take** = 100 × √(met² × (n·v + 3·0.35²) / (n·(n + 3)) + 0.05²). Here v is the variance of the shares from question to question, with the weights of the form, and n = (Σw)² / Σw² is the number of equal questions that the weights are worth. The part with
   0.35 says that a few equal results are not certainty. The 0.05 is what the number is off by when nothing is wrong with the questions.
3. **Placement.** No number before five ranked questions have a result.
4. **Tiers.** Foothill IV to I from 0, 10, 20 and 30. Ridge from 40, 45, 50 and 55. High camp from 60, 65, 70 and 75. Summit from 80. The tier goes by the number as it is shown, with one decimal.
5. **Whose result.** The grade, once it is there. Until then the learner's own marks, labelled "by your count". A question with a part that has no `answer` in its ladder moves the number only with the grade. The grade can move it either way.
6. **The best tier** is the highest that the number has stood at after any graded question, until the season ends. The results count in the order in which the learner had them: as they were marked, and what has no mark comes when the sheet is handed in. One that waits
   for its grade holds up those after it. So a sheet that went badly cannot be left out, and a late grade takes no tier back. A ranked sheet also writes down the best tier that stood when it was dealt, as `best`: a paper that is loaded later changes the weights, and with them the past.
7. **Which questions.** Whole questions from past exams, on topics that were all met. None from a paper that is kept unseen, none that lacks a figure, none seen in the last 30 days.
8. **Which one next.** An exam is a mix, so the next question comes from the unit of the course that is furthest behind: its share of past exams, less its share of the ranked points so far, with the weights of the form. Inside the unit, one never seen comes first, then one whose answers are
   written, then one that the page can show here. What is left goes by a draw that is made once for each question and favours newer papers. A question never seen whose answers are written goes before all others: somebody wrote them so that its result can be seen at once.
9. **The learner picks the length and nothing else.** Practice goes to the weak spots, so its results would give a number that is too low. Picking the topics would give one that is too high.
10. **It opens** once five questions can come. While it is shut the page names the topics that would open it soonest, by drills alone when they are enough. Once a first sheet was dealt, it does not shut again.
11. **Leaving costs.** A question that was started, by a rung, a lock or 60 seconds on its clock, and is then put away with its sheet counts as 0 points. Handing a sheet in starts all its questions, since it opens every answer. A part that the grader finds blank counts as 0
   points as well. A question that was never started can come again.
12. **One at a time.** A ranked sheet that was handed in holds up the next one until every question on it has a result: a mark or a grade on each part. Otherwise a loss could be left out.
13. **Two lost in a row on one day,** by the day of the work, and there is no new ranked sheet until the next day. To look at a finished question again is not work. The one in hand can be finished, and normal sheets stay open. Winning it back while tired is the habit that this feature must not teach.
14. **No decay** for days away.
15. **The season** ends with the day of the final in the profile. After it the number stays what it was, and the real score stands beside it. A late mark or grade of work that was done in time still counts. Later work does not, and a sheet that is put away later keeps the results that it had.
16. The number and the tier change no level and pay no XP. The answers themselves are ordinary evidence: they move levels, pay XP, count for challenges and can come back as a rematch.

## Data

A `sheet` line with the `mode` `ranked`, and `best` once there is a best tier. The marks are `mark` lines ([the result at once](result-at-once.md)). Everything else is worked out from the evidence and the log by `scripts/ranked.py`. The state has `ranked`, and on a ranked sheet `ranked`, and on its questions `rated` and
`stakes`. They are described in [docs/game-page.md](../../docs/game-page.md).

`python3 scripts/ranked.py show` says where the learner stands. `next --minutes 25 --count 3` prints the next questions that have no answers written, in the shape that the `sheet` skill reads.

**How good is the number?** It was tried on 300 made-up learners, with the exam weights and the questions of one real course, over 17 weeks with two sheets of 25 minutes a week. "Inside" is how often the truth lay inside the give or take.

| Learner | Off by, on average | Inside |
|---|---|---|
| the same skill all term | 0 points | 87% |
| gets better every week | 4 points too low | 71% |
| gets better every week, and never-seen questions always come first (without rule 8) | 6 points too low | 60% |

Without rule 8 the end of a term asks about the newest topics only, because their questions are the ones that are left. These learners are made up. The whole papers are the test.

## Steps

1. The rules in numbers are the constants at the top of `scripts/ranked.py`. Every ranked question of the past is counted again by a new rule, so change them between two seasons.
2. The number is `form` and `number`: functions of rows and of a share, with no file behind them. The rows come from `rated`, in the order of the results. Work a new case out by hand before you change them. The self-test has one: the shares 0.4, 0.6, 0.5, 0.8 and 0.7 give a form of 0.61655, and with everything met 61.7, give or take 12.0.
3. The best tier comes from `timeline`. After a change, look at the self-test case that plays 200 made-up seasons, marked, graded, left blank and put away in any order: the best must never fall. With only 25 of them, one way for it to fall went unseen.
4. Which question comes next is `draw`. After a change, let it deal a whole season to a made-up record, and count the units it asked against their weights.
5. When Ranked is open, shut or resting is `Standing.status`. A new reason needs a sentence in `Standing.why_not` for the command line, and one in `shut` in `game/page/ranked.js`.
6. A new field goes into `Standing.state` or `dress`, into `docs/game-page.md`, and then into the page. The page works out nothing.
7. A change of a rule goes into [docs/game.md](../../docs/game.md) as well.

## Checks

- `python3 scripts/ranked.py selftest` passes.
- Normal sheets, however many and however bad, leave the form where it is. They can only raise what was met.
- `python3 scripts/game.py --dir <copy> status` shows the same XP with and without the marks of a ranked sheet.
- After three whole papers, compare each share with the number of the day before. When they differ by more than about ten points, find out why before the number is trusted.

## Done means

- The learner can say in one sentence what the number means, and what would raise it.
- From the last lock to the new number takes a few seconds, when the answers were written beforehand.
