# 0020. The learner's own mark is a claim, and it is kept

Status: accepted, 2026-12-23. Changes one rule of [0015](0015-the-game-reads-evidence-and-writes-no-levels.md).

## Context

A sheet worked on paper has a result when an agent has read the scan. That can be hours later, when the question is no longer in the head. The answer is often there much earlier: it is written with the
ladder, before the sheet is worked. So the learner could compare the two and know within seconds. But decision 0015 lets the game's log hold no result, so that nobody can write one down.

## Options

- **Wait for the grade.** Nothing to build, and the result keeps coming too late to be of use.
- **Keep the marks in the browser.** The log stays clean. They are lost with the browser's storage, the command line cannot see them, and nobody can check later how good they were.
- **Write them as evidence,** graded by the learner. Then a wish can raise a level.
- **Write them in the game's log, as a claim.**

## Decision

The last one. A line of type `mark` says what the learner said of a locked part: right, slip, wrong step, or nothing there. It stands next to the confidence, which is a claim too.

- **Nothing that pays, and nothing that moves a level, reads it.** No XP, no challenge, no badge, no streak, no rematch.
- **Two things do read it:** the result that is shown at once, and the ranked number, which says "by your count" until the grade takes the place of the mark. The best tier is made of grades alone.
- **The grader is not told.** Somebody who has read the learner's opinion leans toward it.

## Consequences

- "No result in the game's log" now reads "no graded result".
- The self-test of `scripts/game.py` works out XP, the weeks, the badges and the streak with and without twenty marks. They must be the same.
- How often the marks agree with the grades can be worked out, and the page shows it. Judging one's own work is a skill of its own.
- Whoever marks too kindly sees a ranked number that is too high, until the grade comes. That is the whole cost.
