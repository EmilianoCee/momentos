# Drills

A drill is a number question that a script writes, marks and explains, with no LLM. The game's page deals them
([game.md](game.md)). Why they stop at L2 is in
[decisions/0016](decisions/0016-drills-mark-themselves-up-to-l2.md).

```bash
python3 scripts/drill.py list                 # every drill, by topic
python3 scripts/drill.py show norm --seed 7   # one question of each form, with its answer and its wrong answers
python3 scripts/drill.py missing "EE 120"     # the heaviest topics of a course that have none
python3 scripts/drill.py selftest             # compare the two routes to every answer
```

## What happens to an answer

| The learner types | It shows | Recorded misstep |
|---|---|---|
| the right number, to three figures. A whole number has to be exact | L2 | none |
| the number that a known wrong step gives, or the right size with the wrong sign | L1 | that step |
| any other number | L0 | none: the script cannot tell what went wrong |
| "I do not know" | L0 | none |
| something that is not a number | nothing | nothing is recorded, and the drill stays open |

The line of evidence is an ordinary one: `compute`, aim 2, no help, `by` set to `drill:` and the form's name. So a drill
can raise a level, pass a review or fail one, exactly like a question from Claude.

## When one is dealt

- **Only when it can move the record today:** the topic is below L2, or it holds L2 and its review is due. A level lost
  at a review comes back on a later day.
- **Each form once a day.** The form not seen for longest comes first. A topic has at least two forms, so two right
  answers are answers to two different questions.
- **One at a time.** A drill stays open until it is answered or the day ends. An unanswered one costs nothing, and its
  form is used up for that day.

`learner/game.jsonl` keeps the form and the seed of each drill dealt, never the answer. The seed gives the same question back.

## Writing one

A drill is a function in `drills/<area>.py`. It takes a random source `r` and returns a `Question`.

```python
@drill("level-sets")                                   # a topic id on the map
def slope_from_spacing(r):                             # the form's name, unique across all files
    step, gap = r.choice([2, 5, 10, 20]), r.choice([0.2, 0.25, 0.4, 0.8])
    return Question(
        f"Contours every {step} °C are {num(gap)} km apart. How large is the gradient, in °C per km?",
        step / gap,                                    # the answer
        root(lambda g: g * gap - step, 0, 1000),       # the same number by another route
        f"The temperature changes by {step} °C in {num(gap)} km.",
        "°C/km",
        [(gap / step, "Turned the ratio over: that is kilometres per degree.")])
```

1. **Two routes to every answer.** The second must not be the first one rearranged. Good second routes: search by brute
   force, integrate numerically, solve with `root`, minimize with `lowest`, or check the definition itself.
2. **Wrong answers with a reason.** Give the number that each usual mistake leads to, the likeliest first, and name the
   step. Say what went wrong, not that it is wrong. One that happens to equal the right answer is dropped.
3. **At least two forms a topic,** and they must ask for different things. New numbers in the same sentence are one form.
4. **One number as the answer, with its unit** in the question and in `unit`. If the sign matters, ask for it.
5. **`steps` is the shortest working that shows the picture,** in two or three sentences, with this question's numbers.
6. **Numbers a person can handle on paper.** Prefer triples such as (3, 4, 5), and small whole numbers.
7. **Fresh wording.** Nothing comes from course materials.

Matrices are written `[1 2; 3 4]` and exponents `e^(−3t)`, and the page draws them. Use `num`, `vec`, `mat` and `terms`
from `scripts/drill.py` to write numbers, vectors, matrices and sums.

## Checking

`selftest` makes 150 random questions of each form. It fails when the two routes disagree, when the right answer to
three figures is marked wrong, when a known wrong answer is not recognised, when a topic has one form or is not on the map, or when a
form repeats itself. `scripts/check.py drills` runs it.

It cannot tell whether the question is clear, or whether a misstep is described correctly. Read `show` at a few seeds for that.

Do not rename a form or change how it draws its numbers on a day when it may be open: the seed would give another question.
Evidence already recorded keeps its own copy of what was asked.
