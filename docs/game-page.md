# The game's page

`game.html` draws what `scripts/game.py` sends. This page says what is sent, what can be asked for, and how the page is put
together. Read [game-framework.md](game-framework.md) first.

## The files

| File | What it draws |
|---|---|
| `game.html` | the frame: the menu, the places where views go, and the house-style block, which is the template's |
| `game/page/core.js` | making elements, talking to the program, the menu, the strip of numbers, the messages |
| `game/page/today.js` | the Play button, the range, the check-in, the day's cards, a drill, the week, the badges that are close |
| `game/page/practice.js` | taking a sheet, normal or ranked, sitting a whole paper, old sheets |
| `game/page/ranked.js` | the ranked number, what it is made of, its line over the season, what raises it, and the choice of a ranked sheet. `Game.ranked.offer` says what a sheet of some length would be, on Today too |
| `game/page/desk.js` | one sheet: the question, the clock, the line about the first two minutes, the locks, the learner's own marks, the ladder, the scans, the grade, the worksheet to print |
| `game/page/bosses.js` | the walls |
| `game/page/badges.js` | the disks |
| `game/page/climb.js` | the calendar, and every topic of the course |
| `game/page/foundations.js` | the topics of the course in rows, each below what it builds on, and one topic with its links |
| `game/page/icons.js` | the icons, one path each |
| `game/page/maths.js` | markdown with TeX in it, turned into MathML |
| `game/page/game.css` | the game's styles, on top of the house style |

They are plain scripts, loaded in order. There is no build step, no library and no request to any other machine.

## How it works

`core.js` asks for `/api/state` every four seconds while the page is in front, and sends back the `stamp` of the last answer. When nothing has
changed, the program says so in one line, and nothing is drawn again. Every action returns the new state, so the page never works out what an action did.

A view is one file and one address:

```js
Game.view("badges", "Badges", "laurel", (box, state, more) => { Game.put(box, ...) });
```

The arguments are the name (`#badges`), the title in the menu, an icon, and a function that draws the state into a box. `more` is what follows the
slash in the address, as in `#climb/u3`. To add a view: make the file, add its `<script>` line and a
`<div id="view-NAME" hidden>` to `game.html`, and add a row to the table above.

What `core.js` offers: `h` and `s` make HTML and SVG elements, `put` fills a box, `icon`, `button`, `bar` and `ring` draw parts, `prose` renders
markdown with TeX, `rich` renders the plain notation of drills, `say` makes a button that copies words for Claude, `toast` shows a message, `act` posts an action,
and `store` remembers a choice in this browser. In `desk.js`, `Game.goOn(sheet)` turns to the question of an open sheet that is next, and starts its clock, and
`Game.underway(sheet)` says which one that is, the time used so far, and whether the clock runs.

**From the map and back.** The map's header links to `game.html`, and the page's header links back to the map. Both are plain relative links, so they also work from disk. There `game.html` cannot read a record: it says how to
start the program, looks for it every 1.5 s at the address in `data-game`, and goes there as soon as it answers.

## The state

`GET /api/state?course=EECS 127&since=STAMP`. Dates are `YYYY-MM-DD`. A share runs from 0 to 1. `null` means that there is none.

```js
{
  today, handle, stamp,                      // stamp: send it back as `since`
  problems: ["..."],                         // lines of the record that could not be read, in words
  rank: { rank, xp, into, size },            // into: XP inside this rank. size: XP this rank takes
  xp_today, xp_week, due,                    // due: reviews due, in every course
  streak: { days, best, today, last_chance },// today: today counts already. last_chance: yesterday was the rest day
  courses: ["EECS 127"], course,             // course: the one that day, units, bosses and stock are about

  day: { checked_in, minutes, course, xp, all_xp,       // xp: for each challenge. all_xp: for all of them
    challenges: [{ type, name, group, icon, where, line, why, minutes, have, goal, done,
                   topic, title, kind, aim,             // null for a side quest
                   learn, picture,                      // learn: the topic is new. picture: the idea in a sentence
                   recall: [BRIEF],                     // for a new topic: what it builds on directly
                   tools: ["signals/convolution.html"], // to open before answering
                   drill }] },                          // true: a drill settles it here
  week: { ends, days_left, xp, all_xp,
    challenges: [{ id, name, group, icon, ends, week, text, have, goal, done, done_on }] },

  drill: { id, topic, title, ask, unit },    // the open drill. The answer is never sent before it is given
  fight: { boss, title, minutes, points, need, total, status, questions: [{ title, points }] },   // status: open, won, lost

  bosses: [{ id, title, sort, xp, date, health, open, concepts, at_target, beaten,
             wall: [["norm", 0.5]] }],       // each topic with the share still to climb
  units: [{ id, title, concepts: [{ id, title, area, level, earned, target, due, mastered, next, why, misstep,
             needs,                          // titles of the foundations in the course that do not hold yet
             builds,                         // ids of all that it builds on directly, those from other courses too
             drill }] }],
  foundations: { holds_at, keystone_at,      // the level at which a foundation holds, and how many topics must build on one to make it a keystone
    held, of,                                // how many of the course's foundations hold, and how many there are
    rows: [["norm"]],                        // ids, from the lowest row up. A topic stands above everything it builds on
    keystones: ["norm"],                     // ids
    ground: [{ ...BRIEF, leads, drill }],    // topics that the course takes for granted. leads: how many of its topics build on it directly
    first: [{ ...BRIEF, leads: ["norm"], outside, drill }] },             // what to see to first. leads: titles. outside: another course teaches it
  badges: [{ id, name, family, icon, line, have, next, tiers: [{ name, need, on }] }],            // on: the day it was earned

  sheet: SHEET,                              // the sheet in hand: open, or waiting for a grade, or graded in the last two days
  waiting: ["sheet-2027-01-20-1"],           // sheets handed in and not graded
  eye: { right, of },                        // how many of the last marked and graded parts were graded as the learner had marked them, or null
  ranked: RANKED,                            // where the learner stands in the course shown, or null when it has no past exams
  sheets: [{ id, date, course, mode, status, minutes, seconds, points, of, share, questions: ["EECS 127 SP24 MT Q1"] }],
  stock: { ready, rematches,                 // questions that can be dealt, and those that beat the learner and can come back
    shelf: { questions, minutes },           // what practice could deal today with every answer written. Play deals from these
    sorts: [{ sort, questions, parts, minutes, shown, ladders, done }],
    exams: [{ exam, questions, points, minutes, reserved, shown, when, sat: [{ date, share }] }] },

  calendar: [{ date, xp }],                  // the last 26 weeks, only the days with XP
  recent: [{ date, topic, title, xp, what, answer }]    // answer: the line of evidence it came from
}
```

### One topic

`GET /api/topic?id=norm&course=EECS 127` gives what the topic builds on and what it leads to. The rules are in [game/features/foundations.md](../game/features/foundations.md).

```js
BRIEF = { id, title, level, due, asked }     // asked: whether it ever had a question. Without one, L0 means unknown

TOPIC = { ...BRIEF, course, inside,          // course: the one it is shown in: the one asked for, or another of the learner's. null: none has it. inside: it is one of its topics
  target, mastered, row, next, misstep, holds_at, keystone,
  essence, tools, drill,
  builds: [{ ...BRIEF, why, outside }],      // what it cannot do without, the ones that do not hold first. why: what carries over. outside: not a topic of the course
  helped: [{ ...BRIEF, why, outside }],      // what only helps to picture it
  leads: [{ ...BRIEF, why, outside }],       // the topics of the course that build on it
  below, carries, size,                      // how many topics lie below it on the whole map, how many of the course lie above it, and how many the course has
  elsewhere }                                // how many topics outside the course build on it directly
```

### Ranked

The rules are in [game/features/ranked.md](../game/features/ranked.md).

```js
RANKED = { status,                           // open. shut: too few questions can come. wait: the last sheet has a question with no result.
                                             // rest: two lost in a row today. dry: every question was asked in the last month. over: the final is past
  number, give, change,                      // of 100, with one decimal. give: give or take. change: what the last question did, or null when there was no number before it
  counted,                                   // how many results are the learner's own count, with no grade yet
  placed, place,                             // questions with a result, up to the number that places the learner
  bands: [{ name, from }],                   // the four tiers, and the number at which each begins
  tier: { name, division, from, to, above: { name, division } },      // where the number is now. above: the next one up, or null
  best,                                      // the best tier of the season, in the same shape
  met, form,                                 // the two shares that the number is made of
  pace,                                      // the printed time as 1, over those of the last ten questions that were timed, or null
  come, opens,                               // questions that can come now, and how many there must be before Ranked opens
  deals: [{ minutes, questions, takes, ready }],         // what a sheet of each length would be. takes: its minutes. ready: with all answers written
  rows: [{ sheet, question, date, share, won, by, change, after }],   // the last ten questions. by: grade, count (the learner's own), away (put away)
  history: [{ date, number, peak }],         // the number at the end of each day that moved it, and the highest of that day. It ends before the first question that waits for its grade
  lifts: [{ id, title, weight, gain, lets_in, drill }],  // up to three topics not met yet, and none once the season is over. gain: points on the number. lets_in: more questions to ask
  papers: [{ exam, date, share, number }],   // whole papers that were sat. number: the ranked number of the day before
  until, score,                              // the day of the final, and the score that the profile has for it
  waits, markable,                           // the sheet that holds up the next one, or null. markable: its marks alone would settle it, since every answer is written
  back }                                     // the day on which waiting alone opens Ranked again, after a rest or when it is dry. null: it does not, or the season is over by then
```

### A sheet

The same shape comes from `GET /api/sheet?id=sheet-2027-01-20-1`.

```js
SHEET = { id, date, course, mode, minutes, status, handed, seconds, scans: ["01.pdf"],    // mode: practice, ranked, exam. status: open, handed, graded, closed
  points, of, share,                         // once it is graded
  called: { right, of },                     // once it is graded: how many of its parts were graded as the learner had marked them, or null
  ranked: { number, tier, placed, place, over },               // on a ranked sheet only: where the learner stands now. over: the season has ended
  questions: [{ n, question, source, sort, minutes, seconds, of,
    pictures: ["/course/eecs-127/sp26-hw3/q1-1.png"], text, figure_missing, paper,        // text: markdown, when there are no pictures
    ladder, rematch,                         // ladder: one is written. rematch: it beat the learner last time
    points, share, own, on_pace, better,     // once it is graded. own: the share earned with no help
    call: { won, points, of, helped, seconds, minutes, printed, last: { won, seconds } },      // the result by the learner's own marks, or by the grade
                                             // where there is one, once every printed part has either. minutes: null below L2. printed: the paper gave the time. last: the last try at it, or null
    rated: { by, won, share, change, after },                    // on a ranked sheet: what the question did to the number, or null
    stakes: { up, down, even },              // on a ranked sheet: what it can still do. even: the points at which the number stays
    parts: [{ part, label, of, minutes, locked, confidence, help, mark,               // mark: right, slip, wrong, blank, or null
      ask,                                   // the words of a twist
      steps: ["cue", "hint", "solution"], opened: { cue: "..." }, next, blank,            // a rung that is not open is not sent
      result: { date, points, shows, note, misstep },
      answer,                                // from the lock on. On a whole paper, from the hand-in on
      topic: { id, title, level }, kind, aim, move }] }] }                                 // null until the part has its grade
```

What an exam-like question is about is a hint, so the topic is sent only with the grade. On a ranked sheet no rung can be opened, and none is sent, before the part is locked.

## What can be asked for

Each is a `POST` with a JSON body, and returns the new state. The body may name the `course` that the page shows.

| Address | Body | What it does |
|---|---|---|
| `/api/checkin` | `minutes` | deals the day, and what the week still lacks |
| `/api/drill` | `topic` | deals a drill |
| `/api/answer` | `text` (or `null` for "I do not know"), `confidence` | marks it. The answer has a `result` |
| `/api/fight` | `boss` | starts a boss fight |
| `/api/play` | `minutes`, and `mode`: `practice` or `ranked` | deals a sheet, from the shelf when that holds enough, and makes the day's check-in when there is none. With a sheet open it does nothing |
| `/api/sheet` | `minutes`, and `sorts`, `unit` or `topic`; or only `exam`; or `mode: "ranked"` with `minutes` | deals a sheet |
| `/api/rung` | `sheet`, `question`, `part`, `rung` | opens the next rung |
| `/api/lock` | `sheet`, `question`, `part`, `confidence` | locks an answer |
| `/api/mark` | `sheet`, `question`, `part`, `mark`: `right`, `slip`, `wrong` or `blank` | keeps what the learner says of a locked answer |
| `/api/lap` | `sheet`, `question`, `seconds` | adds a lap of the clock |
| `/api/handin`, `/api/close` | `sheet` | hands a sheet in, or puts it away |
| `/api/scan?sheet=ID` | the file itself: PDF, PNG, JPEG, HEIC or WebP, up to 40 MB | adds a page of the learner's work |

When the rules say no, the answer is status 409 with `{"error": "a sentence for the learner"}`, and nothing is written.

The program listens on this machine only. It refuses a request whose `Host` or `Origin` is not its own, and a body that is not JSON. It serves only the
files that `file_for` in `scripts/game.py` names.

## Before you finish a change to the page

- `python3 scripts/check.py style game` passes.
- Every view draws with a record that has nothing in it, and with a full one, in light and in dark, at 1280 and at 640 pixels wide.
- Everything can be done from the keyboard. The menu is on the keys 1 to 5, and on Today the Play button is on P. On a sheet, the arrows change the question and T runs the clock. After a lock or a mark the focus moves on by itself.
- Color only for a quantity: XP blue, a boss's health orange, a level teal, time purple. A control is ink.
- Nothing moves when the system asks for less motion, and nothing is drawn again when nothing changed.
