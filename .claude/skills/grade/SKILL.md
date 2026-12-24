---
name: grade
description: Grade a paper sheet from the learner's scan or photos, and record the evidence. Use for 'grade my sheet', 'here is my work' and a scan or PDF of worked problems.
---

# Grade a sheet

You decide three things for each part: the points, the level it showed, and the first wrong step. The topic, the kind of question, the aim, the confidence and the help are already in the log. The levels are in `docs/quiz-protocol.md`, under "Grading": read the anchors before the first part.

## Steps

1. **Get the sheet:** `python3 scripts/sheet.py show --waiting`. It is the oldest one that waits for its grade, or else the one in hand. `also_waiting` names the others. Grade the oldest first, and one that is not the oldest with `--sheet <its id>` on every command. `show` gives, for each part, what is asked, its points, the answer and the solution from the ladder, the topic's rubric, and an open misstep to look for. `scans` lists the pages that the learner dropped on the page of the game.
2. **Find the work.** Use `scans`, and whatever the learner attached in the chat. If a page is missing or too faint to read, ask for it. Do not guess what a line says: a line you cannot read is a question for the learner, not a wrong step.
3. **If the sheet is still open** and the learner says that they are finished, hand it in: `python3 scripts/sheet.py handin`.
4. **If a question has no ladder,** solve it yourself first, with a check script, as in the `sheet` skill. Grade against that and not against a guess.
5. **Read each part on its own.** Follow their working line by line, and stop at the first step that does not follow. What comes after it is judged as if that step had been right. **Leave out what was added after the lock:** once a part is locked the learner sees its
   answer, and goes on in a colour that the page did not have yet. When the colours do not show which part that is, ask. Work after a cue or a hint counts, in whatever colour. `show` does not say how the learner marked their own work, so that it cannot sway you: do not ask before you have graded.
6. **Points:** the paper's own points. Give the share that the working earns, in steps of half a point. An answer with no working earns at most a third, unless the question asked only for the answer.
7. **Level shown:** by the anchors, and not by the points. A right number by the standard procedure is L2. It is L3 when the page also shows why, or predicts, or sketches with the right features, and L4 when a method that nobody named was chosen and used correctly. An arithmetic slip with the right set-up, units and structure costs points and keeps the level. A right number for a wrong reason shows the level of the reason. Between two levels, take the lower.
8. **Blank parts:** a part with nothing written is `"blank": true`. It earns 0 points and is not evidence.
9. **Record all of it at once:** `python3 scripts/sheet.py grade --from - --by "<your model name>"`, with a JSON list on standard input: `[{"part": "1a", "points": 3, "shows": 2, "note": "...", "misstep": "..."}, {"part": "1b", "blank": true}]`. All the parts of the sheet go in together. If one row is refused, nothing is written: fix it and send them all again.
10. **On a ranked sheet** the command also prints what the grades did to the ranked number. Give the number, and say in one sentence what moved it. A grade can lower it: say that plainly, and that the best tier stays.
11. **Say what matters, briefly:** the score, the one misstep that cost the most and the picture that makes the right step obvious, what went well and is worth repeating, and what the game says comes next. The page shows the rest under each part.

## Checks

- `python3 scripts/learner.py check` and `python3 scripts/game.py check` pass.
- `python3 scripts/sheet.py show --waiting` no longer shows the sheet.

## Done means

- Every part has points and a level, or is marked blank.
- Each `misstep` names a step in one sentence that the learner can find on their own page.
- You did not state how much help was used, or award XP: the program does both.
