# 0017. Challenges and badges are rows of data

Status: accepted, 2026-12-22.

## Context

The first game had one weekly challenge at a time, and daily challenges that all said the same thing: reach level x on topic y. A learner gets used to that in a week. Variety
needs many kinds of challenge, and later many more, each added by someone who was not there when the first ones were built. Badges ask for the same thing: count something, over a longer time.

## Options

- **A function for each challenge.** Free, and each one is a place for a new mistake. Forty of them cannot be read in one sitting.
- **An LLM invents the day's challenge.** Endless variety. Nobody can say when it is done, and two days cannot be compared.
- **One small language for conditions,** stored in the data. Any rule can be written, and then the language needs its own tests and its own manual.
- **Rows that name a measure and its filters.** A short list of things that can be counted, written in code and tested, and rows that say which one, how many, and over what time.

## Decision

`scripts/quests.py` holds about seventeen **measures**, such as answers, problems on paper, levels, reviews and exams. Each yields dated ticks. A **daily** side quest is a measure over one day with a goal, a **weekly** challenge is a measure over
one week, and a **badge** is a measure over all time with up to four goals. The rows are in `game/daily.json`, `game/weekly.json` and `game/badges.json`.

- **Three groups a day, three groups a week.** Questions, twists and side quests; progress, craft and habit. One of each group is dealt before a second of any, and within a group the one that has waited longest comes first. That is where the variety
  comes from, and it needs no chance.
- **Each row says what limits it.** A challenge that the record cannot supply is not dealt, and a goal is cut down to what there is.
- **A dealt row keeps its meaning.** It can be retired, never changed.
- **Badges pay no XP.** They are counted over the whole past, so a new badge would otherwise move every rank on the day it is added.

## Consequences

- Most new challenges and all new badges are one line, checked by `python3 scripts/quests.py check`. No test of the engine has to change.
- What nobody has counted yet needs a new measure, with its own case in the self-test.
- A badge added next year is dated in the past, on the day it would have been earned.
- The tables cannot say "a then b" or "a unless b". If a challenge needs that, it gets a measure of its own.
