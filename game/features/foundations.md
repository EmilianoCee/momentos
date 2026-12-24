# Feature: Foundations

```json feature
{
  "id": "foundations",
  "title": "Foundations",
  "status": "built",
  "size": "M",
  "needs": [
    "daily-challenges",
    "the-page"
  ],
  "files": [
    "scripts/foundations.py",
    "scripts/gamebase.py",
    "scripts/quests.py",
    "scripts/game.py",
    "game/page/foundations.js",
    "game/daily.json",
    "game/weekly.json",
    "game/badges.json",
    "index.html",
    "docs/map.md",
    "docs/game-page.md"
  ]
}
```

## Purpose

See which topics build on which, and firm up the ones that others need before going on. Without it, the learner sees "needs ..." beside one topic and never the shape of the course.
How much the basics matter, and what the studies say, is in point 7 of [docs/mastery.md](../../docs/mastery.md). The choice made from it is [decision 0022](../../docs/decisions/0022-direct-foundations-first-and-no-gate.md).

## What the learner sees

- A view, Foundations, on the key 6. The topics of the course stand in rows, each one below everything it builds on. The first row holds what the course takes for granted: topics of other courses.
- Each topic shows its level as four small bars. From L2 on it is tinted. A keystone is bold.
- A click on a topic draws lines to what it builds on, and dashed lines to what it leads to. Beside the rows a panel says what carries over along each line, what only helps to picture the topic, and how much lies below and above it.
- With nothing chosen the panel names up to five foundations to see to first, says how many hold, and answers in six sentences how much the basics matter.
- The arrow keys walk over the topics, Enter chooses one, Escape lets go of it.
- A topic can be reached from its panel on the map, from the small wall beside it in Climb, and from the card of a new topic, which says what it builds on.
- A daily twist, "Test the footing", a weekly challenge, "Firm up the base", and a badge, "Keystone".

## Rules

1. **What counts as building on.** The links of the map. A link that says `"helps": true` gives a picture and not a step. It is shown, and counts for nothing else.
2. **A foundation holds** at L2. Only what a topic builds on directly is ever named as missing.
3. **A row** is one more than the highest row among the topics of the course that a topic builds on. What the course does not teach stands in the first row, "taken for granted", when one of its topics builds on it directly.
4. **A keystone** is a topic that four or more others on the whole map build on directly. It is the same in every course.
5. **The need** of a topic is its weight in the course times the levels that are missing up to its target. A unit further on than the learner has got counts half as much as the one before it.
6. **What waits on a foundation** that does not hold: the need of each topic that builds on it directly, shared among all the foundations that this topic waits for.
7. **See to these first** names the foundations with the most waiting on them, among those that can be started: everything they build on in the course holds.
8. **The next step up** that a day deals goes first to topics whose foundations in the course hold, then to those with an open misstep, then by the need plus half of what waits.
9. **Nothing is locked.** Any topic can be drilled, practiced and asked about at any time.
10. **L0 means "no answer yet"** until there was one. The page says so, because a topic from an earlier course may be known well.

## Data

Nothing is stored. `scripts/foundations.py` works it out from `map/`, the curriculum and the levels. In the state: `foundations`, `builds` on each topic, and `recall` on the card of a new topic. The address of one topic is
`GET /api/topic?id=&course=`. In the facts that challenges count: `keystone`.

`python3 scripts/foundations.py show --course "EE 120"` prints the rows, and `topic convolution` prints one topic with its links.

## Steps

1. The kind of a link is a judgment, made by reading its sentence on the map. To change one, edit `map/<folder>.json` and ask the question in `docs/map.md`: did a student who passed the exam question have to use the foundation?
2. The rows, the needs and the order are `Tower` in `scripts/foundations.py`. It reads no file, so a new rule gets a case with five made-up topics. `HALF`, `LATER` and `FIRST` are the numbers behind rules 5, 7 and 8.
3. `board` makes the part of the state, and `page` makes one topic.
4. The order in which a day deals is `Deck._climb` in `scripts/quests.py`. The twist takes its topic from `pick_footing`.
5. The view is `game/page/foundations.js`. It draws lines from the ids in `builds`, and holds no rule.

## Checks

- `python3 scripts/foundations.py selftest`, `python3 scripts/quests.py selftest` and `python3 scripts/game.py selftest` pass.
- `python3 scripts/check.py map` finds no circle among the needed links.
- In the browser: choose a topic in the middle of a course, and compare its lines with `foundations.py topic`. Then open the address of a topic of another course: the page changes to a course that has it.

## Done means

- For any topic, the learner can say in ten seconds what it builds on and which of those do not hold.
- A learner whose foundations all hold sees no warning anywhere.
