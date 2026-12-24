---
name: sheet
description: Deal a paper practice sheet of real past questions, and write the cue, hint and solution for each part. Use for 'give me a sheet', 'practice problems on <topic>', 'write the ladders for my sheet', 'fill the shelf for <course>', 'write the ladders for my next ranked questions' and 'give me an exam to sit'.
---

# A paper sheet and its ladders

The program picks the questions. You write the help that goes with them. The learner works on paper or a tablet, and comes back with a scan, which the `grade` skill takes. The rules and the file format are in `docs/sheets.md`: read "The ladder" and "The twist" before you write one.

## Steps

1. **Are the ladders for later?** Then deal nothing, and leave an open sheet alone. A command prints the questions that come next, in the shape that `show` uses. Write each by steps 5 to 9, the first one first, and at most six at a time: each one is solved, and checked by a script. Do not tell the learner which
   questions they are, or what they are about: they come next, and unseen.
   - **"Fill the shelf for EECS 127":** `python3 scripts/sheet.py next --course "EECS 127" --count 6`. The shelf holds the questions that have an answer written for every part, and the Play button deals from it. Where `ladder_written` is true, the file is there and some of its parts have no answer yet: add what they lack, and leave the rest as it is.
   - **"Write the ladders for my next ranked questions, 25 minutes":** `python3 scripts/ranked.py next --course "EECS 127" --minutes 25 --count 3`. Take the minutes that the learner named, or 25.
2. **Is a sheet open?** `python3 scripts/sheet.py show`. If one is, go to step 4. If the learner wants another, they hand it in or put it away first (`python3 scripts/sheet.py close`): never do that unasked.
3. **Deal one:** `python3 scripts/sheet.py deal --course "EECS 127" --minutes 50`. Add `--unit`, `--topic` or `--from exam,homework` only when the learner asked for it. For a whole paper against the clock: `--exam "EECS 127 SP24 MT"`. Do not pick the questions yourself. For a ranked sheet: `python3 scripts/ranked.py deal --course "EECS 127" --minutes 25`.
4. **See what is missing.** `show` lists `ladders_to_write`, and for each question the picture or the lines of the source, the official solution if there is one, and the path of the ladder file. If the learner is already working on the sheet, write the ladder of the first question first.
5. **For each question that has none, solve it yourself first,** from the printed question, before you open an official solution. Then compare. If the two differ, find out which is wrong, and say so in the solution when it is the official one.
6. **Write the check script** in `learner/ladders/checks/`: it works out every number by a second route, such as a simulation, a numerical optimizer or a limit, and exits with an error when one is wrong. Run it. With nothing to compute, write `why_no_check` in one line.
7. **Write the ladder file.** For each part: a cue (what you see → **what to do**), a hint (the first real step, not the answer), a solution (picture, then one step a line, then a check), the answer in one line, and the move. Never copy the question's text or the official solution's words. The page shows the answer as soon as the part is locked, and the learner marks their own work against it. So it holds all that earns the points: the result
   with its unit, and for "show that" or "why" the one step that carries the argument.
8. **Add the twist:** one `predict` question and one `limit` question on the main topic of the question, each with its solution. Fresh ones: what happens if this value doubles, or goes to zero? They must be answerable by someone who solved the question.
9. **Check them:** `python3 scripts/sheet.py ladders`. It runs every check script, and names the TeX commands that the page cannot draw.
10. **Tell the learner** how many questions, how many minutes, and where: `python3 scripts/game.py play`, then Practice. Say nothing about which topics the questions test. After filling the shelf, say how many questions are ready now, which is `on_the_shelf` in what `next` prints, and that Play on Today deals them.

## Checks

- `python3 scripts/sheet.py ladders` says that every ladder is in order, and how many check scripts ran.
- `git status` shows nothing new: ladders are private.
- When the ladders were for later, no sheet was dealt.

## Done means

- Every part on the sheet has its three rungs. No cue holds a number of the question, and no hint holds the answer.
- Every number in a solution was worked out by a script that you ran.
- Graded homework that is still open got a cue and a hint, no solution and no answer, and `credit_until` with the day it is due. After that day the two are added, and the line goes.
