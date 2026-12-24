# The game

A scoreboard on top of the learner's record: XP, a rank, daily and weekly challenges, badges, sheets of real past questions, a ranked number, and a boss
for every unit and exam. The goal it pulls toward is the course target, L4 on every concept that carries exam weight.

This page is the rules. How to build more of it is in [game-framework.md](game-framework.md). Why it is built this way is in
[decisions/0015](decisions/0015-the-game-reads-evidence-and-writes-no-levels.md) and
[decisions/0017](decisions/0017-challenges-and-badges-are-rows-of-data.md).

```bash
python3 scripts/game.py play
```

## Who does what

| Part | Done by | What it may write |
|---|---|---|
| Ask a question and grade the answer | an LLM, by the anchors in [quiz-protocol.md](quiz-protocol.md) | one line of `learner/evidence.jsonl`, through `scripts/learner.py` |
| The same, for a number question up to L2 | a drill, by [drills.md](drills.md) | the same line, through the same code |
| Deal real past questions, and time them | `scripts/sheet.py`, by [sheets.md](sheets.md) | what was dealt, opened, locked and timed, in `learner/game.jsonl` |
| Say how a locked answer went | the learner, on the page | a mark, in `learner/game.jsonl`. It pays nothing and moves no level |
| Grade a scan of that work | an LLM, by the `grade` skill | one line of evidence for each part |
| Levels, reviews, fall-backs | `scripts/learner.py`, by [levels.md](levels.md) | generated files |
| XP, rank, streak, challenges, badges, boss health | `scripts/game.py` and `scripts/quests.py`, by this page | what they dealt, in `learner/game.jsonl` |
| What builds on what, and which foundation to see to first | `scripts/foundations.py`, by [game/features/foundations.md](../game/features/foundations.md) | the map, the curriculum and the levels |
| The ranked number, and which question it asks next | `scripts/ranked.py`, by this page | the ranked sheets that it deals, in `learner/game.jsonl` |
| Show it | `game.html` | nothing: it asks `scripts/game.py` |

The LLM's judgment enters in one place, the grade of one answer, and a drill does not need even that. The learner's own judgment enters in one place too, the mark. Only two things use it, and
only until the grade is there: the result that the page shows at once, and the ranked number. Everything after that is arithmetic, and gives the
same score every time. `python3 scripts/check.py game` runs the rules on this page against made-up records.

**Typed or on paper.** A question up to L2 can be answered in the chat, or as a drill. From L3 on it is worked by hand and sent as a photo or a scan: a reason, a sketch and a derivation do not fit in one line.

## XP

Every point traces to a line of evidence. XP never changes a level.

| What you did | XP |
|---|---|
| An answer that shows what was asked, by the level asked for: L1, L2, L3, L4, L5 | 5, 10, 20, 40, 60 |
| One level short | half |
| Anything less | a tenth, because trying a hard question is worth something |
| After a hint, or after the method was shown | half, or a tenth, of the above |
| Said how sure you were, with an unaided answer that had something usable in it | up to 10 |
| First answer on a topic | 10 |
| Passed a review that was due, or won back a lost level | 15 |
| Closed an open misstep | 15 |
| Reached L2, L3, L4, L5 for the first time | 50, 150, 400, 400 |
| Mastered: L4 still held a week later | 300 |
| A daily challenge, and all of the day's | 15 each, then 25 |
| A weekly challenge, and all three | 60 each, then 60 |
| A sheet of 30 minutes or more, graded to the last part | 25 |
| Settled a question that beat you before | 25 |
| Sat a whole past paper for the first time | 200 times the share of its points |
| Beat a boss for the first time | 40 a problem for a unit, 100 a problem for an exam |
| A badge | nothing: it marks what the rest has already paid for |

- **Grinding pays a quarter.** That is a question at or below a level already held, when no review is due, or a third
  answer on the same topic and level in one day.
- **The confidence score** is 10 × (1 − (confidence − outcome)²), where the outcome is 1 for a pass and 0.5 for one level short. Over many answers it pays most to say what you believe.
- **A lost level costs no XP,** and winning it back does not pay the level again.
- **Rank** r starts at 50·r·(r − 1) XP. Each rank costs 100 XP more than the one before. The word "level" is kept for topics.

## The streak

A day counts when it has an unaided answer. One missed day in a row is a rest day and breaks nothing. Two do. The
streak pays no XP: rest is part of pacing.

## The day

Checking in asks how many minutes you have, and deals up to six challenges that fit. They come in three groups, so that two days are seldom alike:

- **Questions.** Reviews that are due, then the next step up in the chosen course, on concepts that are open. A concept is open when everything it builds on directly in the course, by the links on the map, holds L2. Links that only help to picture it do not count. Among the open ones, a step is worth more when
  other concepts wait for it ([game/features/foundations.md](../game/features/foundations.md)). A concept at L0 is
  taught first, so it is given 12 minutes more. Reviews take at most half the time.
- **Twists.** A topic you already hold, asked from an unusual side: explain it to someone, draw it from memory, push a parameter to its limits, link it to another topic, predict what a tool will show, or fix an old
  mistake.
- **Side quests.** Something to count over the day: a past question on paper, one inside its time, a rematch, drills in a row, confidence that turned out right, three areas in one day.

The places are given out in the order question, twist, side quest, question, question, twist, until the time is used up. Among twists and side quests, the one that has waited longest comes first. The first question is always dealt, even
when it does not fit. [game/CATALOG.md](../game/CATALOG.md) lists all of them.

A question or a twist is done when that day's evidence holds an answer without help, on the same topic, of the same kind and aim, that showed at least L1. It does not have to be right. One answer settles one challenge. What is dealt is
written down, so it does not change during the day.

A question of kind `compute` at L2 can be settled as a drill on the page. A past question comes from Practice. The rest is asked by Claude: say `play my challenges`.

## The week

The first check-in of a week deals three challenges, one from each group:

- **Progress:** new levels, reviews passed, missteps closed, new topics.
- **Craft:** paper questions, questions from three terms, a full sitting, answers without the ladder, explaining, crossing the map.
- **Habit:** four days, saying how sure you are and being right, working inside the time, days with everything done.

The goal is cut down to what the record can give. Only what happens after the deal counts, until Sunday.

## Badges

Badges count over the whole record. Each has up to four tiers, dated by the day the number was reached:

- **Areas of the map.** Topics that reached L2 in maths, signals, systems, circuits, devices and physics, and topics that reached L4.
- **Exams and bosses.** 100% on a whole past paper (Perfect paper), 90%, 70%, papers sat, real exams with their score in the profile, bosses beaten, a boss with every point, units finished.
- **Paper, craft and habit.** Questions worked by hand, rematches settled, missteps closed, kinds of question, streaks, coming back after a break.

A badge is worked out from the evidence, so one that is invented later is dated in the past if it was earned in the past. It is never taken back.

## Paper sheets

Real questions from past exams, homework and discussions, worked on paper or a tablet, with a clock, a ladder of help and a grade for each part. The rules are in [sheets.md](sheets.md). In short: lock an answer before you look at its ladder, hand in a scan, and
a question that beat you comes back.

When the answer to a part was written beforehand, the lock shows it. You mark yourself, right, slip, wrong step or nothing there, and the page says at once whether the question is won: 70% of its points, with no help. The mark is yours, and so it pays
nothing. The grade comes later and counts.

## Play

One press on Today, or the key P, deals a sheet of 15, 25 or 50 minutes, normal or ranked, opens its first question and starts the clock.

- **What is ready comes first.** A question is *ready* when practice could deal it today and every part of it has its answer written. All of these together are the *shelf*. When the shelf cannot fill half of the minutes, Play deals from everything, as Practice does.
- **One press, one sheet.** With a sheet open the button says "Go on", and leads back to the question that is next. A sheet that waits for its grade does not stand in the way.
- **It checks you in** when the day has no check-in yet, with the minutes of the last one, or 30.
- **A wrong press uses up nothing.** A question that you never touched is free again as soon as its sheet is put away: no rung, no lock, and less than 60 seconds on its clock.
- It pays nothing. The answers do.

## Ranked

One number for each course: **the points out of 100 that you would earn on a past final today.** Practice asks what you need. Ranked asks what the exam asks, and shows where you stand.

- **How it is made.** 100 × met × form. *Met* is the share of what past exams asked, the newer ones counting more, that is on topics you have met: one graded answer that showed L1 or more. *Form* is the share of the points that you earn on ranked questions, the newest counting
  most. So the number grows in two ways: meet a new topic, or do better on the old ones.
- **A ranked sheet** has past exam questions only, on topics that you have all met. The program picks them, in the mix of units that past exams have. No cue, hint or solution opens before you lock.
- **It opens** when five such questions can come. **The first five place you:** until then there is no number.
- **It moves at once,** up or down, when you have marked a question. It then says "by your count", until the grade takes the place of your marks.
- **The best tier stays** until the day of the final: Foothill from 0, Ridge from 40, High camp from 60, Summit from 80. The first three have four divisions, from IV up to I. Only grades make a best tier, and a sheet that waits for its grade holds up the ones after it: a bad one cannot be left out.
- **Leaving costs.** A question that you have started, by a lock or a minute on its clock, and then put away counts as 0 points. Handing a sheet in starts all of it, since that opens every answer. A part with nothing on the page counts as 0 points as well.
- **Two lost in a row** on one day, and there is no new ranked sheet until the next day. The one in hand can be finished, and practice stays open. Days away cost nothing.
- It pays no XP and changes no level. The answers do: they are ordinary evidence, like any others.

The reasons, and the numbers behind them, are in [game/features/ranked.md](../game/features/ranked.md). From the command line: `python3 scripts/ranked.py show`.

## Bosses

There is a boss for each unit of a course, and one for each exam: those in `learner/profile.md`, the final, and the
kinds of exam in the newest term the curriculum lists.

- **Health** is the share of the boss's assessed weight that is still short of target. Raising a level does damage.
  Losing one at a review heals it.
- **At half health it can be fought.** A fight is up to five `transfer` problems on its heaviest topics, 10 minutes
  each, with no help. There is one fight a day, and it ends that day.
- **Each problem is worth 4 points:** the level the first answer showed. An answer after a hint scores nothing. 70% wins.
- **The stakes are real.** A fight is ordinary evidence. A good one raises levels, and a bad answer can cost one.
- The time limit is stated, not enforced: the record holds dates, not times.

## The files

`learner/game.jsonl` is append-only, one line per thing dealt or seen. It never holds a graded result.

```json
{"type": "checkin", "date": "2027-01-20", "minutes": 45, "course": "EECS 127", "daily": [{"type": "climb", "topic": "norm", "kind": "compute", "aim": 2, "mode": "grow", "minutes": 6, "learn": false, "why": "..."}, {"type": "problem", "goal": 1, "minutes": 15, "why": "..."}]}
{"type": "weekly", "date": "2027-01-20", "challenge": "climb", "goal": 2}
{"type": "fight", "date": "2027-01-24", "boss": "eecs-127-u1", "title": "Norms and least squares", "sort": "unit", "minutes": 50, "topics": ["norm", "least-squares"]}
{"type": "drill", "date": "2027-01-20", "id": "drill-2027-01-20-1", "topic": "norm", "form": "norm_of", "seed": 1033809997}
{"type": "sheet", "date": "2027-01-20", "id": "sheet-2027-01-20-1", "course": "EECS 127", "mode": "practice", "minutes": 18, "questions": [{"question": "EECS 127 SP26 HW3 Q1", "minutes": 18, "parts": [{"part": "a", "topic": "norm", "kind": "transfer", "aim": 4, "of": 4, "minutes": 9}]}]}
{"type": "rung", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "part": "a", "rung": "cue"}
{"type": "lock", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "part": "a", "confidence": 60}
{"type": "mark", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "part": "a", "mark": "slip"}
{"type": "lap", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "seconds": 840}
{"type": "handin", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1"}
{"type": "blank", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1", "question": "EECS 127 SP26 HW3 Q1", "part": "a"}
{"type": "close", "date": "2027-01-20", "sheet": "sheet-2027-01-20-1"}
```

The `mode` of a sheet is `practice`, `ranked` or `exam`, a whole paper. A ranked one can carry `best`: the number at which the best tier began that stood when it was dealt. `mark` is what the learner said of a locked part: `right`, `slip`, `wrong` or
`blank`. The newest one counts. `blank` as a line of its own says that a part had nothing written on it when it was graded. `close` puts a sheet away with no grade. The order of the lines matters: a `rung` before the `lock` of the same part is help, and one after it is not.

The page is served to this machine only. The server hands out the map, the tools, the scoreboard, and the pictures of the questions on this machine, never the record itself, and refuses requests that come from another site.

## Changing a rule

The numbers are constants at the top of `scripts/game.py`, and those of Ranked at the top of `scripts/ranked.py`. Change one there and on this page, add a case to
`selftest`, and everything is recomputed from the same evidence. A challenge or a badge is a row in `game/`.
[game-framework.md](game-framework.md) says how to add one, and what never changes.
