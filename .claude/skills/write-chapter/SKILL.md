---
name: write-chapter
description: Write a short workbook chapter (picture, recipes, worked examples, problems, answers, time budget) for one heavily examined idea, with every number checked by a script. Use for 'write a chapter on <topic>', 'write-chapter <course> <topic>', or when real problems keep stalling on a missing method.
---

# Write a chapter

A chapter is a short textbook section aimed at one exam. It has the picture, the recipes, worked examples, a
faded example, five problems with answers, the slips that cost points, and a time budget. It lives in the
learner's private workbook, `learner/workbook/`, because it is pitched at one learner's exam, record and
schedule. The skeletons are `templates/chapter.md` and `templates/chapter-check.py`. The workbook is described in
`docs/learner-record.md`.

## Is it worth writing?

A chapter costs the learner 30 to 50 minutes. Write one only when all three hold, and otherwise say why not and
point to past items to work instead:

1. **It carries exam weight.** Its topics are near the top of
   `python3 scripts/learner.py next --exam "<course> <EXAM>" -n 20`, or have one of the larger numbers in the
   Exams column of `curricula/<course>.md`.
2. **The gap is method, not practice.** `python3 scripts/learner.py show <topic>` shows the learner below target,
   and their answers or open missteps show a missing step or a missing picture. If they have the method and only
   need repetitions, real past items serve them better.
3. **It fits the time left.** With less than two days to the exam, write only the picture, the recipes and P5:
   the fast path.

One chapter is one picture. Topics that the same picture answers go in one chapter (the sampling theorem,
aliasing and reconstruction are one chapter). Two pictures make two chapters.

## Steps

1. **Read the learner.** Read `learner/profile.md` for the exam and its date, and `learner/workbook/README.md` if
   it exists, for the schedule, the naming in use and any exams kept for timed runs. Run
   `python3 scripts/learner.py show <topic>` for each topic: its level and any open misstep.
2. **Find what the exam asks.** From `curricula/<course>.json`, list the items that assess these topics, newest
   first, and count them by exam kind. With `course-survey/` present, `python3 scripts/assessed.py "<course>" <tags>`
   gives the same list, and the survey's notes give each item's shape. Read items in `course-materials/` only to
   learn their style. Never copy one, and never open an item kept for a timed run.
3. **Place the files.** Follow the workbook's layout if it has one. Otherwise: the chapter at
   `learner/workbook/<course>/<ID>-<slug>.md`, its script at `learner/workbook/<course>/checks/<ID>.py`, its
   figures in `learner/workbook/<course>/img/`. `<course>` is the id in lowercase with no space (`ee120`). `<ID>`
   is one letter for the course and two digits (S01, S02, ...), and keeps the letter the course already uses.
4. **Write the check script first,** from `templates/chapter-check.py`. Choose the numbers of every example and
   problem, compute every result in the script, and run it. Then copy each number from the script into the
   chapter. A number you worked out in your head goes into an assert before it goes into the prose: heads get
   these wrong.
5. **Write the chapter** from `templates/chapter.md`, section by section, and delete its comments:
   - **Why it matters** gives the count from step 2. **On the final it looks like** gives three to five question
     shapes in your own words, and the past items by identifier only.
   - **Explore it** names the tools listed on these topics in `map/` (their repo paths), or is left out if there
     are none.
   - **Time budget** splits the total by section. **Fast path** is the 20-minute version for exam week.
   - **The picture** comes before any formula, and ends with the two or three questions the whole chapter
     answers.
   - **Recipes** M1 to M5 at most. Numbered steps, each recipe ending with a check the learner can run on their
     own answer.
   - **One worked example per recipe,** with real values and units, each ending with a line "What to see."
   - **The faded example** has the shape of a worked example, with new numbers and blanks.
   - **P1 to P4** are each tagged with a recipe. **P5** is exam style, with several parts and a time limit, and no
     method named. One part is aimed at the learner's open misstep, and says so.
   - **Slips** name concrete wrong steps. **Answers** cover every blank and every problem, with units and the
     check.
6. **Draw the figure** if the picture needs one. Write an SVG from a script in `checks/` (no plotting library is
   needed), one colour per quantity, labels that do not overlap. Look at it: render it with
   `qlmanage -t -s 900 -o <folder> <file>.svg` or headless Chrome, and read the image.
7. **Put it in the plan.** Add the chapter to the workbook README's chapter table and schedule, with its time
   budget. P5 goes on the next day, against a timer, as a spaced test.
8. **Commit it in the learner's own repository:** `git -C learner add workbook`, then
   `git -C learner commit -m "workbook: <ID> <slug>"`. Never add the chapter to the shared repo.

## When the learner works it

- Problems done with the chapter closed and the answers unread are evidence. Grade each against the anchors in
  `docs/quiz-protocol.md` and record it with `python3 scripts/learner.py add`. Work done with the worked examples
  open counts as `--help-given hint`. Anything written after reading the answers is not evidence.
- `check <ID>` means: ask one fresh question per topic of the chapter, not taken from it, by the `quiz` skill,
  and record each answer.
- If you change a problem's numbers later, write the new version its own answer and hint. Never point to the old
  answer, whose numbers no longer match.

## Rules

- **Write it fresh.** No sentence, figure or problem from `course-materials/`, even though the workbook is
  private: a copied past item is spoiled for timed practice, and the chapter may be shared one day.
- **Every number comes from the script you ran** (hard rule 8). `j` is the imaginary unit. Units on every number.
  Define each symbol once.
- **Picture first, then the formula. Write plainly.** Short sentences. Maths in `$...$` so that a Markdown
  preview renders it.
- **About 150 to 220 lines.** Longer means two pictures: split it.

## Checks

- `python3 learner/workbook/<course>/checks/<ID>.py` prints that all checks pass.
- Every worked example, the faded example and every problem has a labelled block in the script.
- The figure was rendered and looked at. Every relative link in the chapter opens.
- `git status` in the shared repo shows nothing new from this chapter.

## Done means

- The chapter, its script and any figure are in the learner's workbook and committed there.
- The script passes, and every number in the chapter is in it.
- The workbook README lists the chapter, its time budget, and the day of its P5.
