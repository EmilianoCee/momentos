# 0021. A ranked number may go down, and the best tier stays

Status: accepted, 2026-12-23.

## Context

XP only grows, so it says how much was done. A level moves seldom. Nothing on the page answers "am I better than last week?". Ranked does, with one number that moves after every question: the points that the
learner would earn on a past final today. A number that cannot fall says nothing when it rises. But [game-framework.md](../game-framework.md) keeps "Losing XP or badges" out, and players of ranked games are known to protect a rating by not playing.

## Options

The learner was asked two things.

What may drop?

- **The number, and the tier with it,** as in most ranked games. The strongest pull, and the highest price for a bad evening.
- **The number alone.** The best tier that was reached stays until the final.
- **Nothing.** No ranked number at all.

When does it move?

- **At once,** by the learner's own marks. The grade takes their place later.
- **With the grade only.**

## Decision

The number alone may drop, and it moves at once.

It is an estimate, as a level is, and not a reward that is taken back. XP and badges still never fall. Three rules keep a bad evening small: two lost questions in a row close Ranked until the next day, days away cost nothing, and practice never
touches the number except to raise it. Three rules keep it honest: the program picks the questions, a topic that was not met counts as 0, and a question that was started and put away counts as 0.

## Consequences

- The number was tried on 300 made-up learners, with the exam weights and the questions of one real course, and two ranked sheets of 25 minutes a week. For a learner whose skill stays the same it was right on average, and the truth lay
  inside its "give or take" 87% of the time. For one who improves week by week it ran 4 points behind, and the truth lay inside 71% of the time. These are made-up learners. The real test is a whole paper: the page puts its share next to
  the number of the day before.
- A new past paper changes the weights, and with them every number of the past. In that course, one paper more or less moved the share that is met by 1.3 points on average, and by 4 at most. So the number can shift when
  papers are loaded in the middle of a term.
- The best tier must not vanish that way. Each ranked sheet writes down the best tier that stood when it was dealt. It is the one thing in the log that was worked out and is kept: the page has promised it.
- Grades arrive in any order. If each one counted as soon as it came, a good sheet could set a best tier while a bad one before it waited, and the late grade would take it back. So a result that waits for its
  grade holds up those after it, for the best tier only. In 2,000 made-up seasons, marked, graded, left blank and put away in any order, the best tier never fell. Under the first rule it fell
  in 239 of 1,000.
