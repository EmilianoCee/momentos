# 0019. Only a due review widens the gap

Status: accepted, 2026-12-22. Changes one rule of [0003](0003-level-rules-and-fall-backs.md).

## Context

Each passed review moves the next one further out: 3, 7, 14, 30, 60, 120 days. The code did that for every answer at the held level, also for several in one evening. Six right answers at L2 on one day put the next review two months away. With drills and
the game, many answers a day are now normal.

## Options

- **Count one pass a day.** Better, and three days of practice in a row would still move the review a month out.
- **Move the date by how early the answer came.** Closer to how memory works, and harder to explain and to test.
- **Only a review that is due moves the date.**

## Decision

An answer that shows the held level before the review is due leaves the date where it is. One given on the day or later passes the review and moves it to the next gap. A failed answer drops the level at any time, as before.

## Consequences

- Practising ahead costs nothing and gains no time off. The review still comes.
- On the first learner's record, no topic changed: 25 topics were compared before and after.
- The two cases that show the difference are in the self-test of `scripts/learner.py`.
