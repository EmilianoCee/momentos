# 0015. The game is a scoreboard that reads evidence

Status: accepted, 2026-12-22.

## Context

A learner wants the climb to L4 to feel like a game: XP, daily and weekly challenges, boss fights. Those need fixed
rules. But most of this repo runs on an LLM that reads, asks and grades, and an LLM that also hands out points would
hand out different points each day.

Only one step needs judgement: deciding what one answer showed. Decision 0002 already isolates it. The LLM writes one
line of evidence, and a script does the rest.

## Options

- **The LLM runs the game,** awarding XP and declaring wins as it goes. Quick to start. Nothing is repeatable, and praise turns into points.
- **A separate game with its own progress.** Rigid, but then there are two records of what the learner knows, and they will disagree.
- **A points score that also sets the level.** Decision 0003 rejected it: many easy answers would stand in for one hard one.
- **A program that reads the evidence log and computes everything else.** The LLM stays a referee who writes one line and never sees the score.

## Decision

`scripts/game.py` replays `learner/evidence.jsonl` and computes XP, rank, streak, challenges and boss health. Its own
file, `learner/game.jsonl`, is append-only and records only what was dealt: a check-in, a weekly challenge, a fight.
It has no field for a result, so no person and no model can write one down.

- **Every point of XP traces to a line of evidence.** Checking in pays nothing. Neither does a self-rating.
- **XP never changes a level.** A level is what the evidence supports. XP only counts the work.
- **A challenge is won by a matching line of evidence:** the same topic, kind and aim, on the day, unaided. The session that asks the question does not need to know there is a game.
- **XP pays for what moves the record.** Repeating a question already mastered pays a quarter. Each level pays once.

## Consequences

- If the XP rules change, all XP is recomputed from the same evidence. Challenges already dealt stay as dealt.
- The game is only as honest as the grading. The written anchors carry that weight, as before.
- A question a script can mark needs no LLM at all. Numeric drills can add evidence up to L2 that way. L3 and above ask for reasons, so they still need a reader.
- `game.html` is served by the script on this machine only, because a page opened from disk cannot write a check-in.
