# The game's page

`game.html` draws what `scripts/game.py` sends. This page says what is sent, what can be asked for, and how the page is put
together. Read [game-framework.md](game-framework.md) first.

## The files

| File | What it draws |
|---|---|
| `game.html` | the frame: the menu, the places where views go, and the house-style block, which is the template's |
| `game/page/core.js` | making elements, talking to the program, the menu, the strip of numbers, the messages |
| `game/page/today.js` | the range, the check-in, the day's cards, a drill, the week, the badges that are close |
| `game/page/practice.js` | taking a sheet, sitting a whole paper, old sheets |
| `game/page/desk.js` | one sheet: the question, the clock, the locks, the ladder, the scans, the grade, the worksheet to print |
| `game/page/bosses.js` | the walls |
| `game/page/badges.js` | the discs |
| `game/page/climb.js` | the calendar, and every topic of the course |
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
and `store` remembers a choice in this browser.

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
                   tools: ["signals/convolution.html"], // to open before answering
                   drill }] },                          // true: a drill settles it here
  week: { ends, days_left, xp, all_xp,
    challenges: [{ id, name, group, icon, ends, week, text, have, goal, done, done_on }] },

  drill: { id, topic, title, ask, unit },    // the open drill. The answer is never sent before it is given
  fight: { boss, title, minutes, points, need, total, status, questions: [{ title, points }] },   // status: open, won, lost

  bosses: [{ id, title, sort, xp, date, health, open, concepts, at_target, beaten,
             wall: [["norm", 0.5]] }],       // each topic with the share still to climb
  units: [{ id, title, concepts: [{ id, title, area, level, earned, target, due, mastered, next, why, misstep, needs, drill }] }],
  badges: [{ id, name, family, icon, line, have, next, tiers: [{ name, need, on }] }],            // on: the day it was earned

  sheet: SHEET,                              // the sheet in hand: open, or waiting for a grade, or graded in the last two days
  waiting: ["sheet-2027-01-20-1"],           // sheets handed in and not graded
  sheets: [{ id, date, course, mode, status, minutes, seconds, points, of, share, questions: ["EECS 127 SP24 MT Q1"] }],
  stock: { ready, rematches,                 // questions that can be dealt, and those that beat the learner and can come back
    sorts: [{ sort, questions, parts, minutes, shown, ladders, done }],
    exams: [{ exam, questions, points, minutes, reserved, shown, when, sat: [{ date, share }] }] },

  calendar: [{ date, xp }],                  // the last 26 weeks, only the days with XP
  recent: [{ date, topic, title, xp, what, answer }]    // answer: the line of evidence it came from
}
```

### A sheet

The same shape comes from `GET /api/sheet?id=sheet-2027-01-20-1`.

```js
SHEET = { id, date, course, mode, minutes, status, handed, seconds, scans: ["01.pdf"],    // mode: practice, exam. status: open, handed, graded, closed
  points, of, share,                         // once it is graded
  questions: [{ n, question, source, sort, minutes, seconds, of,
    pictures: ["/course/eecs-127/sp26-hw3/q1-1.png"], text, figure_missing, paper,        // text: markdown, when there are no pictures
    ladder, rematch,                         // ladder: one is written. rematch: it beat the learner last time
    points, share, own, on_pace, better,     // once it is graded. own: the share earned with no help
    parts: [{ part, label, of, minutes, locked, confidence, help,
      ask,                                   // the words of a twist
      steps: ["cue", "hint", "solution"], opened: { cue: "..." }, next, blank,            // a rung that is not open is not sent
      result: { date, points, shows, note, misstep },
      topic: { id, title, level }, kind, aim, move, answer }] }] }                         // null until the part has its grade
```

What an exam-like question is about is a hint, so the topic is sent only with the grade.

## What can be asked for

Each is a `POST` with a JSON body, and returns the new state. The body may name the `course` that the page shows.

| Address | Body | What it does |
|---|---|---|
| `/api/checkin` | `minutes` | deals the day, and what the week still lacks |
| `/api/drill` | `topic` | deals a drill |
| `/api/answer` | `text` (or `null` for "I do not know"), `confidence` | marks it. The answer has a `result` |
| `/api/fight` | `boss` | starts a boss fight |
| `/api/sheet` | `minutes`, and `sorts`, `unit` or `topic`; or only `exam` | deals a sheet |
| `/api/rung` | `sheet`, `question`, `part`, `rung` | opens the next rung |
| `/api/lock` | `sheet`, `question`, `part`, `confidence` | locks an answer |
| `/api/lap` | `sheet`, `question`, `seconds` | adds a lap of the clock |
| `/api/handin`, `/api/close` | `sheet` | hands a sheet in, or puts it away |
| `/api/scan?sheet=ID` | the file itself: PDF, PNG, JPEG, HEIC or WebP, up to 40 MB | adds a page of the learner's work |

When the rules say no, the answer is status 409 with `{"error": "a sentence for the learner"}`, and nothing is written.

The program listens on this machine only. It refuses a request whose `Host` or `Origin` is not its own, and a body that is not JSON. It serves only the
files that `file_for` in `scripts/game.py` names.

## Before you finish a change to the page

- `python3 scripts/check.py style game` passes.
- Every view draws with a record that has nothing in it, and with a full one, in light and in dark, at 1280 and at 640 pixels wide.
- Everything can be done from the keyboard. The menu is on the keys 1 to 5. On a sheet, the arrows change the question and T runs the clock.
- Colour only for a quantity: XP blue, a boss's health orange, a level teal, time purple. A control is ink.
- Nothing moves when the system asks for less motion, and nothing is drawn again when nothing changed.
