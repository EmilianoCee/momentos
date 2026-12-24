# Paper sheets

A sheet is a set of real questions, dealt by the game, worked on paper or a tablet, and graded by an agent from a scan.
It is how most of the climb from L2 to L4 happens. Drills ([drills.md](drills.md)) cover what a typed number can show.

```bash
python3 scripts/sheet.py deal --course "EECS 127" --minutes 50   # also --from exam,homework, --unit u3, --topic svd
python3 scripts/sheet.py deal --exam "EECS 127 SP24 MT"          # a whole paper, against the clock
python3 scripts/sheet.py show                                    # the sheet in hand, with all that its ladders need, as JSON
python3 scripts/sheet.py show --waiting                          # the oldest sheet that waits for its grade, with all that a grader needs
python3 scripts/sheet.py next --course "EECS 127" --count 6      # the ladders to write next, so that the Play button finds its questions ready
python3 scripts/sheet.py handin                                  # also: close, to put it away without a grade
python3 scripts/sheet.py grade --from grades.json                # every part at once
python3 scripts/sheet.py ladders                                 # validate the ladders, run their check scripts, and name the TeX that the page cannot draw
python3 scripts/sheet.py pool "EECS 127"                         # what there is to deal from
python3 scripts/ranked.py deal --course "EECS 127" --minutes 25  # a ranked sheet. Also show, and next
```

## The loop

| Step | Who | What happens |
|---|---|---|
| 1. Deal | `scripts/sheet.py`, from the page or the command line | picks whole questions that fit the time and the learner's record |
| 2. Ladder | an agent, by the `sheet` skill | writes a cue, a hint and a solution for each part that has none yet |
| 3. Work | the learner | on paper, with the clock running. The page shows each question as it was printed |
| 4. Lock, then look | the page | the learner locks an answer with a confidence. Then the ladder is free. Before the lock, a rung is help, and the log says so |
| 5. Mark | the learner | the lock shows the answer, if the ladder has it. The learner calls the part right, a slip, a wrong step, or blank, and the page says at once whether the question is won. A claim, not a grade ([decision 0020](decisions/0020-the-learners-own-mark-is-a-claim.md)) |
| 6. Hand in | the learner | drops the scan on the page, or attaches it in the chat |
| 7. Grade | an agent, by the `grade` skill | one decision per part: points, the level it showed, and the first wrong step |
| 8. Score | `scripts/game.py` | XP, badges, and the questions that come back as a rematch |

The agent decides only step 7. It never says how much help was used: the log does.

What the learner writes after the lock goes in a color that the page does not have yet. The grader leaves it out.

## What is dealt

- **Whole questions,** never one part of one. A question of 10 minutes or more counts as a whole problem, and shorter ones count for less.
- **What the learner needs:** reviews that are due and open missteps first, then topics below their target, times how heavily exams ask for them.
- **What the learner is ready for:** a topic already met, one whose foundations hold L2, or one from the units of the course in order, up to the first that is less than half
  met. A part four levels above the topic counts half, and a homework from much later in the term waits. To go further, the learner names a unit.
- **A mix.** After each pick, questions on the same topic, from the same paper and of the same sort count for less.
- **A paper kept unseen.** The newest midterm, the newest final, and any paper named under `reserved` in the profile are never dealt in pieces until they have been sat whole.
- **A practice midterm** that a course hands out (`MTP` in the survey) is dealt question by question, as exam questions are. It is never a paper to sit, and never kept unseen.
- **Not twice in 30 days,** except as a rematch: a question on which the learner earned less than 70% with no help can come back after three days. A question that was never touched is free again as soon as its sheet is put away: no rung, no lock, and less than 60 seconds on its clock.
- **From the shelf, for the Play button.** The shelf is every question that could be dealt today and that has an `answer` in its ladder for each part, so its result can be seen at once. Play deals by the same weights, from the shelf alone. When the shelf cannot fill half of the minutes, Play deals from everything, as
  Practice does. "Fill the shelf for EECS 127" asks an agent for more, by the `sheet` skill.

The kind of question, its level and its minutes come from the task in the survey (`TASKS` in `scripts/sheet.py`): to compute is `compute` at L2, to sketch is `sketch` at L3, to explain is
`explain` at L3, and to derive, prove, formulate or design is `transfer` at L4. On an exam the minutes are its printed length, shared out by points. A part with no printed points is worth 4.

## A ranked sheet

Practice deals what the learner needs. A ranked sheet deals what the exam asks, to see where the learner stands: whole questions from past exams, on topics that were all met, in the mix of units that past exams have. The learner
chooses the length and nothing else. No rung opens before the lock, and there is no twist. A question that was started and then put away counts as 0 points. How the number is worked out is in [game.md](game.md), and every rule is in
[game/features/ranked.md](../game/features/ranked.md).

## Sitting a whole paper

`--exam` deals every question of one paper, in order. The ladders stay closed until it is handed in. The share counts all the points, so a blank part costs what it was worth. 70%, 90% and 100% each have a
badge. The first sitting of a paper pays XP by its share.

## Where questions come from

A question is named by its source, as in `EECS 127 SP24 MT Q7a`. The names, and the topics each one asks about, are in
`curricula/<course>.json`. The questions themselves are course material, so they stay on this machine:

| Folder (never tracked) | Holds |
|---|---|
| `course-materials/` | the files the learner collected: exams, homework, discussions |
| `course-survey/*.tsv` | one row per part of a question: its kind of task, points, and a note in our own words |
| `course-survey/pictures/` | a picture of each question, cut from its PDF, and `index.json` (below) |
| `learner/ladders/` | the ladders written so far |
| `learner/scans/` | the learner's work. Kept out of the record's own git as well |

`python3 scripts/materials.py` reads the files and makes the pictures. Without any of these folders a sheet still works:
it names its questions, and the learner brings their own copy.

### `course-survey/pictures/index.json`

```json
{
  "EECS 127 SP24 MT": {
    "file": "eecs_127/sp24_mt_prob.pdf", "kind": "pdf", "solutions": null, "minutes": 120,
    "questions": {"Q7": {"page": 5, "pictures": ["eecs-127/sp24-mt/q7-1.png", "eecs-127/sp24-mt/q7-2.png"]}}
  },
  "EE 120 FA25 FINAL": {
    "file": "ee_120/exam/FA25_EE120_Final.md", "kind": "md", "solutions": null, "minutes": 170,
    "questions": {"Q1": {"line": 35, "end": 61}}
  }
}
```

`file` and `solutions` are paths inside `course-materials/`. `pictures` are paths inside `course-survey/pictures/`. `minutes` is the
time printed on the exam, or null. `line` and `end` are the first and last line of the question in a markdown file.

## The ladder

Three rungs for each part, opened one at a time. The learner tries first, with no notes.

| Rung | What it gives | What it must not give |
|---|---|---|
| cue | what in the question should trigger which method. One or two sentences | a formula with this question's numbers in it |
| hint | the first real step, or the picture that makes it obvious | the answer |
| solution | the shortest full working, picture first, one step a line, with a check at the end | a jump the learner could not fill in |

Opening the cue or the hint before the answer is locked makes it count as hinted. Opening the solution makes it count as shown. After the lock, every rung is free: that is how to check oneself.

One file a question, `learner/ladders/<course>/<source>-<question>.json`, all lowercase with hyphens, as in
`learner/ladders/eecs-127/sp20-mt-q3.json`:

```json
{
  "schema": 1,
  "question": "EECS 127 SP20 MT Q3",
  "parts": {
    "a": {
      "cue": "\"Variance along a direction\" → **a quadratic form in the covariance matrix.**",
      "hint": "Write the variance of the projected points as $u^\\top C u$. Which $u$ of length 1 makes it largest?",
      "solution": "**Picture.** The cloud of points is an ellipse...\n\n$$\\sigma^2(u) = u^\\top C u$$\n\n**Check:** ...",
      "answer": "$\\lambda_1$, along the first eigenvector",
      "move": "variance along $u$ → $u^\\top C u$"
    }
  },
  "twist": {
    "predict": {"topic": "pca", "ask": "One point of the cloud moves ten times further out along the second axis. What happens to the first direction?", "solution": "..."},
    "limit": {"topic": "pca", "ask": "The two variances become equal. Which direction is first now?", "solution": "..."}
  },
  "check": "checks/sp20_mt_q3.py",
  "why_no_check": null
}
```

- A question with no parts has one part, named `""`.
- `answer` is one line. The learner compares their own with it as soon as the part is locked, so it says all that a full answer must have, as in "$\lambda_1$, because the variance along $u$ is $u^\top C u$". A question with a part that has no `answer` has no result
  before the grade.
- Text is markdown: paragraphs, **bold**, lists, tables, `$…$` and `$$…$$`. The page draws the maths itself.
- `move` is one line, cue → move. It is what should stay in the head after the question is forgotten.
- `twist` is optional, and so is each of its two questions. See below.
- `check` is a script in `learner/ladders/checks/` that works out every number by a second route, in less than a minute. What no script can check, as in a
  proof, `why_no_check` names in one line. A question that has both kinds of part fills both.
- The question's own text is not copied into the ladder. Use `j` for the imaginary unit, and a unit on every number.
- **A question that is set for credit right now gets a cue and a hint, and no solution and no answer, until it has been handed in.** Its ladder says `"credit_until": "2027-02-03"`, the day after which the two are added and the line goes.

### The twist

A level of L3 or L4 needs answers of different kinds: to predict what a change does, and to say where an idea stops working. Past papers seldom ask either. So a question can end with one part that they
did not print: `predict` at L3 (a value moves: what happens?) or `limit` at L4 (it goes to zero, or to infinity: what is left?). The program picks the one that the topic needs next. It is 4 points, has only a
solution, and is left out of the score of the question. The `sheet` skill writes both when it writes a ladder, always fresh.

## Scans

A PDF or a picture (PNG, JPEG, HEIC, WebP), up to 40 MB each. They go to `learner/scans/<sheet>/01.pdf` and so on, and are served to this machine only. HEIC from a phone is turned into JPEG, so that it can be read.

## Grades

`grade` takes a list, one row for each part, and records all of them or none:

```json
[{"part": "1a", "points": 3, "shows": 2, "note": "right set-up, sign lost in the second line", "misstep": "moved the minus sign out of the norm"},
 {"part": "1b", "blank": true}]
```

`points` are the paper's. `shows` is the level by the anchors in [quiz-protocol.md](quiz-protocol.md). Each row becomes one line of evidence with the `item`, its `points` and `of`, dated by the day the sheet was handed in. The
topic, the kind, the aim, the confidence and the help are filled in from the log. A blank part is written in the game's log only: having had no time is not evidence about the topic.

## Loading more questions

Follow the `load-questions` skill. `course-survey/files.json`, written by hand, says which file holds which paper:

```json
{"EECS 127 SP24 MT": {"file": "eecs_127/sp24_mt_prob.pdf", "solutions": null, "minutes": 120}}
```

`python3 scripts/materials.py scan` then cuts the pictures and writes the index, and `check` makes sure that every file it names is there. A question is dealt when a concept in the curriculum names it, and it is shown when the
index has its picture or its lines.

**A paper that the program cannot cut by itself,** such as a scan, or a paper with answers written on it, gets `cuts`: for each question its strips, as the page, the top and the bottom, in fractions of the page's height.

```json
{"EE 128 FA04 MT": {"file": "ee_128/ee128_fa04_mt1.pdf", "solutions": null, "minutes": null, "cuts": {"Q1": [[1, 0.12, 0.41]], "Q2": [[1, 0.42, 0.63], [2, 0.05, 0.2]]}}}
```

With `cuts`, only the questions it names get a picture. Leave out a question whose answer cannot be separated from it.

**A file that shows the answers** has itself as its `solutions`. A question that can be seen only there, next to its answer, is not dealt at all.

**An old paper is often partly outside the present course.** Its other parts stay in the local table with a tag that starts with `outside:`, and no concept names them. They keep their share of the paper's time, so the parts
that are dealt get no more than they had. A paper is offered whole, or kept unseen, only when at least three quarters of it can be asked.

**A letter is missing from a picture,** often a Greek one, when the file does not carry its font. `FONTCONFIG_FILE=<a file that maps Symbol to another font>` in front of the scan command draws it with a font of this machine.
