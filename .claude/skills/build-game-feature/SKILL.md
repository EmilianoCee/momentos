---
name: build-game-feature
description: Build or change one feature of the game from its spec, or write the spec for a new one. Use for 'build the next game feature', 'add a daily challenge', 'add a badge' and 'write a spec for <idea>'.
---

# Build a game feature

The game is made of rows of data, a few measures that count things, and one place that adds them up. Most ideas are one row. `docs/game-framework.md` says which kind of change is which: read it all, once, before the first change.

## Steps

1. **Find the spec.** "The next game feature" is the first row of `game/BACKLOG.md` whose needs are all built. A named one is in `game/features/`. For a new idea, read `docs/game-design.md` first: it may have been looked at. Then copy `templates/game-feature.md`, fill in every section, and show it to the learner before you build. A new challenge or badge that is one row needs no spec of its own: it belongs to `game/features/daily-challenges.md`, `weekly-challenges.md` or `badges.md`.
2. **A spec with the status `decide` is a question.** Ask it, with its options and the recommendation, and stop until there is an answer. Write the answer into the spec, and set the status to `planned`, or to `parked` when the learner does not need it now.
3. **Name the kind of change** from the list in `docs/game-framework.md`: a row, a measure, a pick or a supply, a line in the log, a rule for XP, or a view. Take the smallest that does it.
4. **Copy the learner's record** to a scratch folder, and note what `python3 scripts/game.py --dir <copy> status` says. Never test on `learner/`.
5. **Work through the Steps of the spec in order.** Write the self-test case before the code that makes it pass. Run the one self-test that covers it after each step.
6. **If the page changes,** read `docs/game-page.md`, run the game on the copy with another port and `--today`, and look at it: empty and full record, light and dark, 1280 and 640 pixels wide, keyboard only.
7. **Compare `status` on the copy with what you noted.** If the XP moved and the spec does not say that it should, stop: a rule has changed for the past.
8. **Update the pages that describe it:** `docs/game.md` for a rule, `docs/game-page.md` for a field, a decision record in `docs/decisions/` for a change of principle.
9. **Close the spec:** status `built`, `files` as they now are, and Steps rewritten to say how to change it. Then `python3 scripts/build.py` and `python3 scripts/check.py`.

## Checks

- `python3 scripts/check.py` passes, all sections.
- `python3 scripts/game.py --dir <copy> status` differs from before only as the spec says.

## Done means

- Everything under "Done means" in the spec is true, and you tried it in the running game.
- The rules in `docs/game-framework.md`, under "Rules that every feature keeps", still hold.
- Someone who has not read this conversation could change the feature from its page.
