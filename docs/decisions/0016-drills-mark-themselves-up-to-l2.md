# 0016. Drills mark themselves, up to L2

Status: accepted, 2026-12-22.

## Context

Decision 0015 left the LLM one job, grading an answer. For a question whose answer is one number, even that is not
needed: a script can compute the number and compare. That makes the lower part of the climb quick, repeatable and
free. The risks are a wrong answer key, an exercise that can be ground for points, and a script claiming to see
understanding that it cannot see.

## Options

- **A fixed bank of questions.** Easy to check once. The learner remembers the answers by the third review.
- **The LLM writes questions ahead of time and a script marks them.** Fresh, but nobody has checked the answer key.
- **Functions that make a question from random numbers,** each with its answer computed twice. More work per question, and any number of questions after that.
- **Multiple choice.** Can be marked at any level, but it tests recognising an answer and rewards guessing.

## Decision

A drill is a function in `drills/`. `scripts/drill.py` makes the question, marks the number and explains it.

- **A drill shows at most L2.** A number proves that the procedure was carried out. L3 asks why it works, and only a reader can judge a reason.
- **Every answer is computed by two routes,** and the self-test compares them on many random questions. An error in a drill should be found there.
- **A wrong answer is matched against known wrong steps.** If it fits one, it shows L1 and the step is recorded as the misstep. If it fits none, it shows L0 and no cause is invented.
- **A drill is dealt only when it can move the record,** each form once a day. There is nothing to grind.
- **`scripts/game.py` records the answer through the same code as every other answer.** The level rules do not know that drills exist.

## Consequences

- A topic can go from L0 to L2 with no LLM. L3 and L4, where most of the climb is, still need one.
- The answer never reaches the page before the learner has answered. Someone who reads `learner/game.jsonl` and runs the seed can find it, and only fools themselves.
- A right method with an arithmetic slip that no known wrong step predicts shows L0. A human grader would be kinder. The learner can ask Claude for another question.
- Decision 0013 stands: tools still carry no practice questions. Drills live on the game's page, where answers are recorded.
