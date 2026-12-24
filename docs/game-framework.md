# Building the game

How the game is put together, and how to add to it. The rules as the learner meets them are in [game.md](game.md). Every
feature, built or planned, has a spec in `game/features/`, and [game/BACKLOG.md](../game/BACKLOG.md) lists them in order.
To build one, follow the `build-game-feature` skill. For a new idea, read [game-design.md](game-design.md) first: what other
games do, what the studies say, and which ideas were looked at already.

## The idea in one paragraph

Two files hold the facts. `learner/evidence.jsonl` says what an answer showed: a person, a model or a script graded it.
`learner/game.jsonl` says what the game dealt and what the page saw. Everything else is worked out from those two, each time
it is asked for: levels, XP, badges, the health of a boss. So a rule can change, a badge can be invented next year, and the
whole history is counted again by the new rule. Nothing has to be migrated, and no model ever awards a point.

## The layers

```
 a graded answer                              a deal, a rung, a lap, a hand-in
 learner/evidence.jsonl                       learner/game.jsonl
        │                                            │
        ▼                                            ▼
 scripts/learner.py  levels, reviews          scripts/gamebase.py  the log's lines, dates, courses
        │                                            │
        └───────────────┬────────────────────────────┘
                        ▼
 scripts/quests.py   what can be counted (measures), what is dealt (supplies, picks), from the tables in game/*.json
 scripts/sheet.py    paper sheets: which past questions, their ladder, their scans, their grades, the learner's own marks
 scripts/ranked.py   the ranked number of a course, and which question it asks next
 scripts/foundations.py   what a course builds on, and which foundation to see to first
 scripts/drill.py    drills: questions a script writes and marks
 scripts/game.py     XP, ranks, bosses, the state for the page, the server
                        │  GET /api/state
                        ▼
 game.html + game/page/   draws the state. It holds no rule and no number of its own
```

| You want to change | Look in |
|---|---|
| what a challenge or a badge says, counts or asks for | `game/daily.json`, `game/weekly.json`, `game/badges.json` |
| what can be counted | the measures in `scripts/quests.py` |
| what gets dealt, and when | `SUPPLIES`, `PICKS`, `deal_day` and `deal_week` in `scripts/quests.py` |
| what pays, and how much | the constants at the top of `scripts/game.py`, and `replay` |
| which past question comes next | `weighed` for the scores and `choose` for the picks in `scripts/sheet.py`, and `draw` in `scripts/ranked.py` for a ranked sheet |
| which topic counts as a foundation, and which to see to first | the links in `map/`, and `Tower` in `scripts/foundations.py` |
| how the ranked number moves | the constants at the top of `scripts/ranked.py`, `form` and `number` |
| what the log may hold | `LINES` in `scripts/gamebase.py` |
| what the page is told | `Game.state` in `scripts/game.py`, and [game-page.md](game-page.md) |
| how it looks | `game/page/`, one file for each view |

## Rules that every feature keeps

1. **No graded result in the game's log.** `learner/game.jsonl` says what was dealt, opened, locked or timed, and what the learner said of an answer. What an
   answer showed goes into `learner/evidence.jsonl`, through `scripts/learner.py`. A mark by the learner is a claim: nothing that pays or moves a level reads it
   ([0020](decisions/0020-the-learners-own-mark-is-a-claim.md)).
2. **Worked out, never stored.** No total, no badge and no streak is written to a file. The one exception is the best tier that a ranked sheet was dealt with
   ([0021](decisions/0021-a-ranked-number-may-go-down.md)).
3. **A row that has been dealt keeps its meaning.** Do not change what it counts. Set `"retired": true` and add a new row with
   a new id. Old weeks then still read as they did. A badge is never dealt, but an earned tier must not vanish: change what a badge
   counts only if everything that counted before still counts. Otherwise retire it too, and give the new one a new name.
4. **Badges pay no XP.** Otherwise a new badge would move the rank of everyone who had already earned it.
5. **Deal only what can be done.** A challenge has a supply, and its goal is cut down to it. When there is less than the least goal, it is
   not dealt. Neither is one that today's work has already finished.
6. **Doing the work is enough.** A daily question counts when it is answered without help and shows at least L1. It does
   not have to be right. Being wrong costs a level at most, never a streak.
7. **Help comes from the log, not from memory.** A cue opened before the answer was locked is help. The page saw it.
8. **XP never changes a level,** and no feature may ask for the same proven question again and again for points.
9. **Course text stays on this machine.** The program may show it from `course-materials/`. A tracked file never holds it.
10. **A drawn number comes from the program.** If the page needs a number, add it to the state.

## Which kind of change is it?

Take the first line that fits. The higher up, the less can go wrong.

### 1. A new challenge or badge that counts something already counted

This is one row, and no code. `python3 scripts/quests.py list` shows every row and what it counts, and
[game/CATALOG.md](../game/CATALOG.md) lists the measures with their filters.

1. Add the row to `game/daily.json`, `game/weekly.json` or `game/badges.json`. The fields are below.
2. If it needs an icon that is not there, add one line to `game/page/icons.js`: one path, in a 24 by 24 box, no fill.
3. Run `python3 scripts/quests.py check`. It says in words what is wrong with a row. Look in the catalog first: the name or the count may be taken.
   A row needs a case in `cmd_selftest` only when it uses its filters in a way that no case covers yet.
4. Look at it on a copy of the record (see "Trying it out").

### 2. A challenge that counts something new

1. Write the measure in `scripts/quests.py`: a function of the world `w` that yields `(date, how much, key)`. Two things with
   the same key count once in a window. Use `None` when each one counts. Its filters are its arguments. The first line of its docstring is
   printed in the catalog, so write it for a reader.
2. Add it to `MEASURES`. If it needs a fact that `World` does not have, add the fact in `replay` in `scripts/game.py`.
3. Add a case to `cmd_selftest` in the same file: one record that should count, and one that should not.
4. Then add the row, as in 1.

### 3. A new way to choose a topic, or a new limit on what is dealt

1. A **pick** is a generator in `scripts/quests.py` that yields `(topic, extra fields)`, best first. Add it to `PICKS`.
2. A **supply** is a line in `SUPPLIES`: a function of the deck that gives a number, and the words for it. If it needs a fact that `Deck` does not
   have, add an argument to `Deck` and pass it in `Game.checkin` in `scripts/game.py`.
3. Add a case to `cmd_selftest`, with a record where it gives something and one where it gives nothing.

### 4. A new thing for the log to remember

1. Add the type to `LINES` in `scripts/gamebase.py`: a function that says what is wrong with a line, and a key when it may
   happen only once.
2. Write it in one place, through `append_log`. Give a commit message only for what ends a step, not for each click.
3. Describe the line in [game.md](game.md), under "The files".
4. Ask first whether it is a result. If it is, it belongs in the evidence.

### 5. A new rule for XP

1. Change the constant or `replay` in `scripts/game.py`. Every past day is paid again by the new rule, so say in the change
   what it does to a real record: run `status` before and after on a copy.
2. Change the table in [game.md](game.md). Add a case to `cmd_selftest` in `scripts/game.py`.

### 6. A new view, or a new part of one

Read [game-page.md](game-page.md). Add what it needs to `Game.state`, describe the field there, and draw it in `game/page/`.

## The fields of a row

Every row has an `id` (never reused), a `name`, an `icon` and a `line`, the sentence the learner reads.

**`game/daily.json`** has three groups. A **core** row is an ordinary question. A **twist** asks for one topic in an unusual way.
A **side** quest counts things over the day.

| Field | In | Meaning |
|---|---|---|
| `group` | all | `core`, `twist` or `side` |
| `where` | all | who asks: `ask` (Claude), `page` (a drill), `paper` (a sheet), `any` |
| `why` | all | one sentence: what this kind of question is good for |
| `ask` | core, twist | what Claude is told to ask. It must leave no doubt about the form of the question |
| `kind`, `aim` | twist | the kind of question and the level it is pitched at, as in the evidence |
| `pick` | twist | how the topic is chosen |
| `needs` | twist | what the answer must also do: `mended`, `review`, `regained` or `first` |
| `count`, `goal`, `supply` | side | what is counted, how many (a number, or `[least, most]`), and what limits it |
| `minutes` | twist, side | what it is taken to cost |
| `from_minutes` | side | the shortest day it is dealt on |

**`game/weekly.json`** has the groups **progress** (levels and reviews), **craft** (ways of working) and **habit** (turning up).
A week gets one of each. Fields: `count`, `goal`, `supply`, and `needs_days`, the number of days that must be left in the week. A goal is a number,
or `[least, most]`: `[3, 3]` means exactly three, or nothing.

**`game/badges.json`** has the families `areas`, `exams`, `paper`, `craft` and `habit`. Fields: `count`, and `tiers`, up to four
numbers that go up. The names of the tiers are at the top of the file. The date of a tier is the day its number was reached.

## How a day and a week are dealt

The day has six places, in this order: core, twist, side, core, core, twist. Each place takes the next challenge that fits the
minutes left. Reviews take at most half the time. Within twists and side quests, the one that was dealt longest ago comes first.
The week deals one row from each of its three groups, by the same rule.

## Trying it out

Never test on the learner's own record. A copy and another port keep it out of reach, and `--today` lets you play tomorrow.

```bash
cp -R learner /tmp/try-record
```

```bash
python3 scripts/game.py --dir /tmp/try-record --today 2027-01-20 play --port 8199
```

Without a browser, deal a day and a week from the command line, and read them with `status`:

```bash
python3 scripts/game.py --dir /tmp/try-record --today 2027-01-20 checkin --minutes 60
```

Stop the program with Ctrl-C and start it again after a change to a script. A change in `game/page/` only needs the page reloaded.

## A spec for each feature

A spec is `game/features/<id>.md`, copied from `templates/game-feature.md`. It has a block of data and seven sections: Purpose, What the
learner sees, Rules, Data, Steps, Checks, Done means. `scripts/check.py` makes sure that they are there.

| Status | Meaning | Its Steps say |
|---|---|---|
| `built` | it works today | how to change it without breaking it |
| `planned` | decided, and ready to be built from the page alone | how to build it, one tested step at a time |
| `decide` | it needs an answer from the learner first | the question, the options, and what each one costs |
| `parked` | the learner was asked, and does not need it now | how it would be built, for the day the answer changes |

`order` puts the planned ones in line. "Build the next game feature" means the first row of [game/BACKLOG.md](../game/BACKLOG.md) that is
planned and whose `needs` are all built. When it is done, set its status to `built`, and rewrite its Steps to say how to change it.

## What was left out on purpose

What was taken from other games, and the ideas that wait, are in [game-design.md](game-design.md). These stay out:

- **Coins, a shop, or paid skips.** They reward spending, and there is nothing to buy that helps.
- **A leaderboard.** There is one learner. The opponent worth beating is a paper from last year, and your last try at it.
- **Losing XP or badges.** A wrong answer already moves the level it concerns. A second punishment teaches hiding. The ranked number does fall: it is an
  estimate, as a level is, and the best tier stays ([0021](decisions/0021-a-ranked-number-may-go-down.md)).
- **Reminders and countdowns that pressure.** One missed day is a rest day. The game never says otherwise.
- **Points for time spent.** Time is recorded to learn pacing. Paying for it would pay for being slow.
