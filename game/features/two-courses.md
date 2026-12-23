# Feature: Two courses in one day

```json feature
{
  "id": "two-courses",
  "title": "Two courses in one day",
  "status": "planned",
  "order": 4,
  "size": "M",
  "needs": [
    "daily-challenges",
    "paper-sheets",
    "play-button"
  ],
  "files": [
    "scripts/gamebase.py",
    "scripts/quests.py",
    "scripts/sheet.py",
    "scripts/game.py",
    "game/page/today.js",
    "docs/game.md",
    "docs/game-page.md"
  ]
}
```

## Purpose

A term has more than one course. Today the learner picks one at check-in, and all new questions come from it, so the other can be forgotten for a week without a word. The program shares the day out instead, by how near each
exam is and by how much is missing.

## What the learner sees

The check-in asks for the minutes, as now, and below them stands "New questions from": **both**, EECS 127, EE 121. Both is pressed already. Each card with a topic names its course.

## Rules

Decided on 2026-12-23: the program shares the day. The other two ways were one course a day, chosen by the learner, and one course a day, chosen by the program.

1. The **running** courses share the day: those marked `now` whose final is not over, or the `next` ones when there is none. A course without a curriculum has no questions, so it is not among them. When no course is running,
   the day is dealt from the one that `pick_course` gives, as it is now.
2. How hard a course pulls: the share of its weight that is short of target, times (1 + 28 / days to its next exam in the profile). Days count as at least 7. Without a date, the bracket is 1.
3. Its share of the new questions is its part of all the pulls, and never less than half of an equal part: a quarter with two courses, a sixth with three. Courses that would fall below that get exactly that, and the others
   divide the rest by their pulls.
4. Each place for a new question goes to the course with the largest `share × (places + 1) − had`. `places` is how many new questions were dealt in the last 14 days, today included, and `had` is how many of them came from that
   course. A tie goes to the smaller share. When the course has nothing to give, the next one takes the place.
5. A new question is a `climb` or a `ground`. Only these count, and only these get a `course`. Reviews, twists and side quests come from every course, as they do now.
6. The Play button shares as well. Its check-in names no course. Its sheet comes from the course that rule 4 gives when minutes of sheets are counted in place of questions. In Practice the learner still chooses.
7. With one running course, a day is dealt exactly as before.

## Data

The `checkin` line gets `courses`, a list, next to `course`, which stays the first of them. A `climb` and a `ground` get their `course`. Old lines have neither and stay valid: their one course is the line's. New in the state:
`day.courses`, `course` on a challenge, and `day.sheet_from`, the course that the Play button would take.

## Steps

1. In `scripts/gamebase.py`, add `running(rec)` by rule 1, next to `courses_of`. Cases: a `now` course whose final has passed is left out, and `next` ones count only when no `now` one is left.
2. In `scripts/game.py`, add `pull(rec, course)` by rule 2. The missing share is worked out as `bosses` does it for a unit, over all concepts of the course.
3. In `scripts/quests.py`, let `Deck` take a list of courses. `climb` becomes one list for each course, and `drills` goes through all of them. The supplies that count `d.climb` count them together.
4. Add `shares(pulls)` by rule 3, and `turn(shares, had)`, the course that gets the next place by rule 4. With shares of 3/4 and 1/4, and two places a day, five days are dealt AB, AA, AB, AA, AB. Put this into the self-test.
5. In `core()` in `deal_day`, take from the climb of the course whose turn it is, and write the `course` into the challenge.
6. In `Game.checkin`, build the deck from `running` when no course was asked for, or from the one that was. `paper`, `terms` and `rematches` are added up over the courses of the deck. Write both fields. `Game.play` uses `turn` with the
   minutes of the sheets.
7. In `Game.state`, add the three fields. `task()` there builds the challenge that the page sees, so it has to pass `course` on.
8. In `today.js`, draw the choice at the check-in. For "both", send `course: null`: `act` in `core.js` adds the course of the page to every request that has none. Name the course on a card when the day has more than one.
9. Update `docs/game.md`, "The day", and `docs/game-page.md`.

## Checks

- With one running course, nine days deal the same as before the change. Compare the lines without `courses` and `course`.
- `python3 scripts/quests.py selftest` passes, with the new cases.

## Done means

- In a week with five check-ins of 45 minutes and two running courses, each has a new question on at least two days. With 15 minutes a day there is one place a day, and the smaller course can wait four days.
- As an exam comes near, its course takes more of the day, and the other one never disappears.
