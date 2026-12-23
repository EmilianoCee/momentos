---
name: sheet
description: Deal a paper practice sheet of real past questions, and write the cue, hint and solution for each part. Use for 'give me a sheet', 'practice problems on <topic>', 'write the ladders for my sheet' and 'give me an exam to sit'.
---

# A paper sheet and its ladders

The program picks the questions. You write the help that goes with them. The learner works on paper or a tablet, and comes back with a scan, which the `grade` skill takes. The rules and the file format are in `docs/sheets.md`: read "The ladder" and "The twist" before you write one.

## Steps

1. **Is a sheet open?** `python3 scripts/sheet.py show`. If one is, go to step 3. If the learner wants another, they hand it in or put it away first (`python3 scripts/sheet.py close`): never do that unasked.
2. **Deal one:** `python3 scripts/sheet.py deal --course "EECS 127" --minutes 50`. Add `--unit`, `--topic` or `--from exam,homework` only when the learner asked for it. For a whole paper against the clock: `--exam "EECS 127 SP24 MT"`. Do not pick the questions yourself.
3. **See what is missing.** `show` lists `ladders_to_write`, and for each question the picture or the lines of the source, the official solution if there is one, and the path of the ladder file. If the learner is already working on the sheet, write the ladder of the first question first.
4. **For each question that has none, solve it yourself first,** from the printed question, before you open an official solution. Then compare. If the two differ, find out which is wrong, and say so in the solution when it is the official one.
5. **Write the check script** in `learner/ladders/checks/`: it works out every number by a second route, such as a simulation, a numerical optimiser or a limit, and exits with an error when one is wrong. Run it. With nothing to compute, write `why_no_check` in one line.
6. **Write the ladder file.** For each part: a cue (what you see → **what to do**), a hint (the first real step, not the answer), a solution (picture, then one step a line, then a check), the answer in one line, and the move. Never copy the question's text or the official solution's words.
7. **Add the twist:** one `predict` question and one `limit` question on the main topic of the question, each with its solution. Fresh ones: what happens if this value doubles, or goes to zero? They must be answerable by someone who solved the question.
8. **Check them:** `python3 scripts/sheet.py ladders`. It also says which TeX commands the page cannot draw.
9. **Tell the learner** how many questions, how many minutes, and where: `python3 scripts/game.py play`, then Practice. Say nothing about which topics the questions test.

## Checks

- `python3 scripts/sheet.py ladders` says that every ladder is in order, and runs its check scripts.
- `git status` shows nothing new: ladders are private.

## Done means

- Every part on the sheet has its three rungs. No cue holds a number of the question, and no hint holds the answer.
- Every number in a solution was worked out by a script that you ran.
- Graded homework that is still open got a cue and a hint, and no solution.
