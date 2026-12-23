---
name: play
description: Run the learner's daily challenges or a boss fight from the game. Use for 'check in', 'play my challenges', 'daily challenges' and 'start my boss fight'.
---

# Play

The game decides what is asked. You ask it and grade it, exactly as in a quiz. A script works out the score, so you never award XP, tick a challenge or declare a win. The rules are in `docs/game.md`, and the loop is in `docs/quiz-protocol.md`: read the second before the first question.

## Steps

1. **Is there a record?** If `learner/profile.md` does not exist, say so, offer the `onboard` skill, and stop.
2. **Get the questions:** `python3 scripts/game.py questions`. An open boss fight comes first, then today's challenges. One that the learner has already settled as a drill on the page is not listed.
3. **If `checked_in` is false,** ask how many minutes the learner has, and run `python3 scripts/game.py checkin --minutes <n>`. Then repeat step 2.
4. **If they ask for a fight and none is open,** run `python3 scripts/game.py status` to list the bosses, let the learner choose, and run `python3 scripts/game.py fight <boss-id>`. If the script refuses, give its reason. Do not work around it.
5. **Run the loop of the `quiz` skill,** steps 3 to 8: the order given, one fresh question at a time, a confidence first, no hint before an answer, and each answer recorded with `python3 scripts/learner.py add` before the next question. Use the `kind` and `aim` of the item: a different kind does not complete the challenge. `brief` says what this challenge asks for beyond that, and `with` names a second topic that belongs in the question.
6. **`answer_on` says how it is answered.** `typed`: in the chat. `paper`: the learner works it by hand and sends a photo or a scan. Say so with the question, and grade what is on the page.
7. **An item with `learn` set to true is new to the learner.** Teach it first, by `prompts/learning-preprompt.md`. The closing question is the challenge, asked at the item's `kind` and `aim`.
8. **In a fight,** say the time limit at the start, give no teaching between problems, and do not name the topic. Hints score nothing, so say so if one is asked for. Give the full feedback after the last problem.
9. **Side quests and sheets.** `side_quests` are counted by the program: mention them, and do not run them. If `sheets_to_grade` is not empty, offer the `grade` skill. If a side quest wants a paper question, offer the `sheet` skill.
10. **At the end,** run `python3 scripts/game.py status` and repeat its first lines.

## Checks

- `python3 scripts/learner.py check` and `python3 scripts/game.py check` pass.
- Every answered question has exactly one line of evidence.

## Done means

- No XP, rank or win was stated that the script did not print.
- An answer was graded the same as it would have been outside the game. A challenge left undone stays undone.
