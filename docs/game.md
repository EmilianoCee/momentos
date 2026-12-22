# The game

A scoreboard on top of the learner's record: XP, a rank, daily and weekly challenges, and a boss for every unit and
exam. The goal it pulls toward is the course target, L4 on every concept that carries exam weight. Why it is built
this way is in [decisions/0015](decisions/0015-the-game-reads-evidence-and-writes-no-levels.md).

```bash
python3 scripts/game.py play
```

## Who does what

| Part | Done by | What it may write |
|---|---|---|
| Ask a question and grade the answer | an LLM, by the anchors in [quiz-protocol.md](quiz-protocol.md) | one line of `learner/evidence.jsonl`, through `scripts/learner.py` |
| The same, for a number question up to L2 | a drill, by [drills.md](drills.md) | the same line, through the same code |
| Levels, reviews, fall-backs | `scripts/learner.py`, by [levels.md](levels.md) | generated files |
| XP, rank, streak, challenges, boss health | `scripts/game.py`, by this page | what it dealt, in `learner/game.jsonl` |
| Show it | `game.html` | nothing: it asks `scripts/game.py` |

The LLM's judgement enters in one place, the grade of one answer, and a drill does not need even that. Everything after that is arithmetic, and gives the
same score every time. `python3 scripts/game.py selftest` runs the rules on this page against made-up records.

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
| The weekly challenge | 100 |
| Beat a boss for the first time | 40 a problem for a unit, 100 a problem for an exam |

- **Grinding pays a quarter.** That is a question at or below a level already held, when no review is due, or a third
  answer on the same topic and level in one day.
- **The confidence score** is 10 × (1 − (confidence − outcome)²), where the outcome is 1 for a pass and 0.5 for one level short. Over many answers it pays most to say what you believe.
- **A lost level costs no XP,** and winning it back does not pay the level again.
- **Rank** r starts at 50·r·(r − 1) XP. Each rank costs 100 XP more than the one before. The word "level" is kept for topics.

## The streak

A day counts when it has an unaided answer. One missed day in a row is a rest day and breaks nothing. Two do. The
streak pays no XP: rest is part of pacing.

## The day

Checking in asks how many minutes you have and deals at most five challenges that fit. The first is always dealt,
even when it does not fit.

1. Reviews that are due, from any course, for up to half the time.
2. The next step up in the chosen course, on concepts that are open, those with an open misstep first and then the
   heaviest. A concept is open when everything it rests on in the course, by the links on the map, holds L2.
3. More reviews, if there is time left.

A concept at L0 is taught first, so it is given 12 minutes more. The minutes per question are estimates.

A challenge is done when that day's evidence holds an unaided answer on the same topic, of the same kind and aim, that
showed at least L1. It does not have to be right. What is dealt is written down, so it does not change during the day.

A challenge of kind `compute` at L2 can be settled as a drill on the page. So can any topic below L2 in the course, from
the list of concepts. The rest is asked by Claude: say `play my challenges`.

## The week

The first check-in of a week deals one challenge. The calendar picks it from those the record can support: close
missteps, pass reviews, earn new levels, say how sure you are, or answer on four different days.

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

`learner/game.jsonl` is append-only, one line per thing dealt. It never holds a result.

```json
{"type": "checkin", "date": "2027-01-20", "minutes": 30, "course": "EECS 127", "daily": [{"topic": "norm", "kind": "compute", "aim": 2, "mode": "grow", "minutes": 6, "learn": false, "why": "..."}]}
{"type": "weekly", "date": "2027-01-20", "challenge": "climb", "goal": 2}
{"type": "fight", "date": "2027-01-24", "boss": "eecs-127-u1", "title": "Norms and least squares", "sort": "unit", "minutes": 50, "topics": ["norm", "least-squares"]}
{"type": "drill", "date": "2027-01-20", "id": "drill-2027-01-20-1", "topic": "norm", "form": "norm_of", "seed": 1033809997}
```

The page is served to this machine only. The server hands out the map, the tools and the scoreboard, never the record
itself, and refuses requests that come from another site.

## Changing a rule

The numbers are constants at the top of `scripts/game.py`. Change one there and on this page, add a case to
`selftest`, and all XP is recomputed from the same evidence.
