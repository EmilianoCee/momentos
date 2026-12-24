# What the game can deal

<!-- Generated from game/*.json and scripts/quests.py by scripts/build.py. Do not edit. -->

To add a row, read [docs/game-framework.md](../docs/game-framework.md).

## Daily challenges

| Id | Name | Group | What the learner reads | What counts |
|---|---|---|---|---|
| `review` | Keep it warm | core | *topic*: a question at the level you hold | an answer on the topic |
| `climb` | Next step up | core | *topic*: the question that moves it on | an answer on the topic |
| `ground` | New ground | core | Meet *topic*, then answer one question on it | an answer on the topic |
| `teach` | Teach it back | twist | Explain *topic* to someone who has not had the course | `explain` at L3 |
| `sketch` | Draw it from memory | twist | Sketch *topic*, with named axes and the points that matter | `sketch` at L3 |
| `edge` | Push it to the edge | twist | *topic*: send one parameter to zero, then to infinity | `limit` at L3 |
| `bridge` | Build a bridge | twist | What carries over from *topic* to *topic*? | `connect` at L3 |
| `foresee` | Call it before you see it | twist | *topic*: say what will move, then open the tool and look | `predict` at L3 |
| `mend` | Fix an old mistake | twist | *topic*: the step that went wrong last time | an answer on the topic |
| `footing` | Test the footing | twist | *topic*: one standard problem, because other topics build on it | `compute` at L2 |
| `problem` | One real problem | side | Work one past question on paper, start to finish | problems |
| `bare` | Ladder closed | side | Earn at least half the points on a past question, with the ladder closed | problems (ladder false, share 0.5) |
| `pace` | Beat the clock | side | Finish a past question inside its time, with at least half the points | problems (on_pace true, share 0.5) |
| `rematch` | Rematch | side | Take a question that beat you, and do better | problems (better true) |
| `drills` | Hat trick | side | Get 2 to 3 drills right, on any topics | answers (by drill, passed true) |
| `calls` | Call your shot | side | Make 3 good calls: sure and right, or unsure and short | calls |
| `mixed` | Three terrains | side | Answer in 3 different areas of the map | distinct (each area) |
| `kinds` | Change of tools | side | Answer 3 different kinds of question | distinct (each kind) |

## Weekly challenges

One of each group a week.

| Id | Name | Group | What the learner reads | What counts |
|---|---|---|---|---|
| `climb` | Gain height | progress | Earn 2 new levels, L2 or higher | levels |
| `reviews` | Keep the path clear | progress | Pass 2 to 5 reviews on the day they are due, or later | reviews |
| `missteps` | Close the file | progress | Close 1 to 3 open missteps | mended |
| `ground` | Break new ground | progress | Give a first answer on 3 to 5 new topics | firsts |
| `third` | See the picture | progress | Raise 1 to 2 topics to L3 | levels (level 3) |
| `footing` | Firm up the base | progress | Bring 2 to 3 keystones to L2: topics that four or more others build on | levels (level 2, keystone true) |
| `paper` | Pen on paper | craft | Finish 3 to 5 past questions on paper | problems |
| `terms` | Three terms | craft | Finish past questions on paper from 3 different terms | terms |
| `sitting` | A full sitting | craft | Work a sheet of 50 minutes or more, and have it graded | sheets (minutes 50) |
| `bare` | Ladder closed | craft | Earn half the points or more on 2 to 3 past questions, with the ladder closed | problems (ladder false, share 0.5) |
| `rematch` | Settle scores | craft | Do better on 1 to 3 questions that beat you | problems (better true) |
| `teach` | Office hours | craft | Explain, sketch, stretch or connect an idea at L3, 3 to 4 times | answers (kind explain/sketch/limit/connect, shows 3) |
| `kinds` | Full toolbox | craft | Answer 5 different kinds of question | distinct (each kind) |
| `spread` | Cross the map | craft | Answer in 3 to 4 different areas of the map | distinct (each area) |
| `days` | Show up | habit | Answer something on 4 different days | distinct (each day) |
| `calibrate` | Name the odds | habit | Say how sure you are before 10 answers | answers (sure true, shows 0) |
| `calls` | Know what you know | habit | Make 5 to 8 good calls: sure and right, or unsure and short | calls |
| `pace` | On the clock | habit | Finish 2 to 3 past questions inside their time, with half the points or more | problems (on_pace true, share 0.5) |
| `sweeps` | Clean days | habit | Finish every challenge of the day on 2 to 3 days | sweeps |

## Badges

The tiers are Foothill, Ridge, High camp, Summit.

| Id | Name | Family | What it counts | Tiers |
|---|---|---|---|---|
| `area-maths` | Maths | areas | Topics in maths that reached L2 | 3, 10, 25, 50 |
| `area-signals` | Signals | areas | Topics in signals that reached L2 | 3, 10, 25, 40 |
| `area-systems` | Systems | areas | Topics in systems that reached L2 | 3, 10, 25, 40 |
| `area-circuits` | Circuits | areas | Topics in circuits that reached L2 | 3, 10, 25, 40 |
| `area-devices` | Devices | areas | Topics in devices that reached L2 | 3, 10, 25, 40 |
| `area-physics` | Physics | areas | Topics in physics that reached L2 | 1, 3, 5 |
| `peak-maths` | Maths summits | areas | Topics in maths that reached L4 | 1, 5, 15, 30 |
| `peak-signals` | Signals summits | areas | Topics in signals that reached L4 | 1, 5, 12, 25 |
| `peak-systems` | Systems summits | areas | Topics in systems that reached L4 | 1, 5, 12, 25 |
| `peak-circuits` | Circuits summits | areas | Topics in circuits that reached L4 | 1, 5, 12, 25 |
| `peak-devices` | Devices summits | areas | Topics in devices that reached L4 | 1, 5, 12, 25 |
| `peak-physics` | Physics summits | areas | Topics in physics that reached L4 | 1, 3, 5 |
| `exam-perfect` | Perfect paper | exams | Whole past exams with every point earned | 1, 2, 5 |
| `exam-ninety` | Nearly spotless | exams | Whole past exams at 90% or more | 1, 3, 8 |
| `exam-seventy` | Through the gate | exams | Whole past exams at 70% or more | 1, 3, 8 |
| `exam-sat` | Sat the paper | exams | Whole past exams worked against the clock | 1, 3, 8 |
| `real-exam` | On the day | exams | Real exams with 80% or more, from the scores in your profile | 1, 3, 8, 15 |
| `real-perfect` | Full marks | exams | Real exams with every point, from the scores in your profile | 1, 2, 4 |
| `bosses` | Giant killer | exams | Bosses beaten | 1, 5, 15, 30 |
| `untouched` | Untouched | exams | Bosses beaten with every point | 1, 3, 10 |
| `units` | Unit cleared | exams | Course units with every topic at its target | 1, 4, 10, 20 |
| `ink` | Ink | paper | Past questions finished on paper | 5, 25, 100, 300 |
| `bare` | Bare hands | paper | Past questions with every point and the ladder closed | 1, 10, 40, 120 |
| `rematch` | Settled | paper | Questions that beat you once and not twice | 1, 10, 30, 80 |
| `pace` | On pace | paper | Past questions finished inside their time | 3, 20, 75, 200 |
| `keystones` | Keystone | craft | Topics at L2 that four or more others build on | 3, 10, 20, 35 |
| `mended` | Mender | craft | Missteps closed | 1, 10, 30, 80 |
| `regained` | Second wind | craft | Lost levels won back | 1, 5, 20 |
| `teach` | Teacher | craft | Explanations that showed L3 | 1, 10, 30, 80 |
| `sketch` | Steady hand | craft | Sketches that showed L3 | 1, 10, 30 |
| `edge` | Edge walker | craft | Limits taken and explained at L3 | 1, 10, 30 |
| `bridges` | Bridge builder | craft | Connections made at L3 | 1, 10, 30 |
| `kinds` | Full toolbox | craft | Different kinds of question answered | 5, 9 |
| `calls` | Well judged | craft | Good calls: sure and right, or unsure and short | 10, 50, 200, 500 |
| `drills` | Quick draw | craft | Drills answered right | 10, 50, 200, 500 |
| `streak` | Unbroken | habit | The longest run of days | 3, 7, 30, 100 |
| `days` | Regular | habit | Days with an answer | 7, 30, 100, 250 |
| `reviews` | Keeper | habit | Reviews passed | 5, 25, 100, 300 |
| `sweeps` | Clean sweep | habit | Days with every challenge done | 3, 15, 50, 150 |
| `weeks` | Good week | habit | Weeks with every challenge done | 1, 5, 15, 40 |
| `returns` | Back on the trail | habit | Times you came back after a week away | 1, 3, 10 |

## What can be counted

The measures in `scripts/quests.py`. A filter is a field next to `of`.

| `of` | What it counts | Filters |
|---|---|---|
| `answers` | Answers with no help. kind: one or several. shows: the least level shown. passed: showed what was asked. by: drill. sure: with a stated confidence. | `kind`, `shows`, `passed`, `by`, `sure`, `area` |
| `distinct` | Different areas, kinds of question, topics or days among the answers with no help. each: area, kind, topic or day. | `each` |
| `calls` | Answers where the stated confidence was right: sure and passed, or unsure and short. | none |
| `levels` | Levels reached for the first time, L2 and up. level: only this one. area: only this part of the map. keystone: only topics that four or more others build on. | `level`, `area`, `keystone` |
| `reviews` | Reviews passed on the day they were due, or later. | none |
| `mended` | Open missteps closed by a right answer. | none |
| `regained` | Lost levels won back. | none |
| `firsts` | First answers on a topic. | none |
| `problems` | Whole questions worked on paper and graded. ladder: false means no rung was opened. share: the least part of the points earned. on_pace: inside its time. better: it beat you before and not now. sort: exam, quiz, homework or discussion. | `ladder`, `share`, `on_pace`, `better`, `sort` |
| `terms` | Different terms, such as SP24 and FA23, among the past questions finished on paper. | none |
| `sheets` | Whole sheets, graded to the last part. mode: exam means a past exam against the clock, and each exam counts once. share: the least part of the points earned. minutes: the least length. | `mode`, `share`, `minutes` |
| `bosses` | Bosses beaten, each once. share: the least part of the points. | `share` |
| `units` | Course units where every topic has reached its target. | none |
| `exams` | Real exams of the learner's courses, from the scores written in learner/profile.md. share: the least part of the points. | `share` |
| `sweeps` | Days on which every challenge was done. | none |
| `weeks` | Weeks in which every challenge was done. | none |
| `streak` | The longest run of days with an answer. One missed day in a row is forgiven. | none |
| `returns` | Coming back after a week or more without an answer. | none |

## What limits a goal

| `supply` | What there must be enough of |
|---|---|
| `growable` | topics of the course that can go up |
| `fresh` | open topics that have no answer yet |
| `keystones` | topics below L2 that four or more others build on, among what the course builds on |
| `near` | topics at L2 |
| `held` | topics at L2 or higher |
| `reviews` | reviews due by Sunday |
| `missteps` | open missteps |
| `paper` | past questions that can be put on a sheet |
| `terms` | terms among the past questions that can be put on a sheet |
| `rematches` | past questions that beat the learner and are ready to be tried again |
| `drills` | topics that a drill can move today |
| `areas` | areas of the map with something to answer |
| `askable` | anything at all to answer |

## How a twist chooses its topic

| `pick` | It takes |
|---|---|
| `held` | a topic at L2 or higher, the one left alone longest first |
| `tool` | a topic at L1 or higher that has a tool |
| `bridge` | two linked topics that the learner knows, at least one of them at L2 |
| `misstep` | a topic with an open misstep, the oldest first |
| `footing` | a foundation of the course that is below L2, also one from an earlier course, the one that most waits on first |
