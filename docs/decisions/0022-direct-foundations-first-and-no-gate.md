# 0022. Direct foundations first, and no gate

Status: accepted, 2026-12-23.

## Context

The learner asked to see which topics build on which, so that the base is firm before the harder topics, and asked whether the basics matter as much as
people say. The map has the links. The game used them in one place, to choose which topic the day deals. It showed them only as "needs ..." in a list, it
ignored every foundation that belongs to another course, and it treated an analogy like a prerequisite.

What the studies say is in point 7 of [mastery.md](../mastery.md). In short: what a topic uses directly matters, what lies deeper matters when it gets
in the way, and a long gate has a cost of its own.

## Options

- **Lock a topic until everything below it is mastered.** Clear, like a skill tree. The day would be spent far from the course, on topics that may never be
  in the way. And one missing answer about the dot product would close a whole course.
- **Show the links and change nothing else.** Honest, and it leaves the learner to work out what to do about them.
- **Ask for the direct ones at L2, show the rest, and lock nothing.**

## Decision

The third.

- A foundation **holds** at L2, the level at which you can compute with it.
- Only what a topic builds on **directly** is ever named as missing.
- A link on the map can say `"helps": true`. It gives a picture and not a step, so it never holds a topic back.
- Topics of other courses that a course builds on are shown as what it **takes for granted**, and are named like the others when they do not hold.
- The next step up is chosen by the topic's own need, plus half of what waits on it. A later unit counts half as much as the one before.
- Every topic can be drilled and practiced at any time.

## Consequences

- L0 means "no answer yet", and not "weak". For a topic from an earlier course that is often all it means, and the page says so. Two right answers settle it.
- The day deals foundations earlier than before. XP and levels do not change: the same answers pay the same.
- The kind of a link is a judgment. It was made by reading each sentence on the map, and can be changed there.
- "First principles" stays what it was here: the derivation that L5 asks for.
