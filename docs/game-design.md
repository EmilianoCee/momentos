# What makes a game hard to put down

What other games do to hold a player, which part of it helps somebody learn, and what this game takes from it. Read it before you propose a new feature. How to build one is in [game-framework.md](game-framework.md).

## The aim

**Easy to start. Hard to drop in the middle of a question. Easy to stop at the end of one.**

A game company wants hours. A learner wants hours that teach, and the two part where the learner is tired. So this game copies how a match begins and how it holds you, and not how it keeps you from leaving.

## What games do, and what is taken

| What holds a player | For example | Here |
|---|---|---|
| **A start with nothing to decide** | one button, and a match is found | [the Play button](../game/features/play-button.md): one press deals a sheet whose answers are written, and starts its clock |
| **A fair opponent** | League of Legends aims to give each team [a chance of 50%, give or take 1](https://www.leagueoflegends.com/en-gb/news/dev/dev-matchmaking-real-talk/) | the deal weighs what you need and what you are ready for (`need` and `ready` in `scripts/sheet.py`) |
| **An answer at once** | every hit, and a result screen after each match | [the result at once](../game/features/result-at-once.md): the lock shows the answer, you mark yourself, and the question is won or lost |
| **A number with the next step in sight** | [100 points to a division](https://support.riotgames.com/en-us/league-of-legends/gameplay/placements-promotions-series-demotions-and-decay), and a soft landing after a drop | levels, XP, the health of a boss, and [Ranked](../game/features/ranked.md): the points of a past final that you would earn today. The number may drop, the best tier stays |
| **A loss that gives something** | in Hades [a failed run moves the story on](https://www.vice.com/en/article/how-hades-made-a-genre-known-for-being-impossibly-hard-accessible). In Elden Ring [you should see why you died](https://gameinformer.com/interview/2024/06/24/from-softwares-hidetaka-miyazaki-discusses-the-studios-approach-to-difficulty) | the first wrong step, the ladder after the lock, the rematch after three days |
| **Your own past as the opponent** | speedrunners race [their best segments](https://livesplit.org/) | the last try at the same question, in the result at once. Over many questions, the [pacing report](../game/features/pacing-report.md) |
| **A reason to come back** | streaks, missions, [a patch about every two weeks](https://support.riotgames.com/en-us/league-of-legends/gameplay/patch-schedule-league-of-legends) | the day, the week, the streak with its rest day, and the next question by name in [a session that ends](../game/features/session-end.md) |
| **Other people** | friends in the same match | not built: see the table of ideas below |
| **No last page** | ["one more turn"](https://www.gamedeveloper.com/game-platforms/just-one-more-turn---game-development-tips-and-tricks-from-the-creator-of-civilization-sid-meier-), and [a price for leaving](https://support.riotgames.com/en-us/league-of-legends/penalties/away-from-keyboard-afk-faq) | the opposite: [a session that ends](../game/features/session-end.md) |
| **Rewards by chance, for money** | loot boxes. Spending on them [goes along with problem gambling](https://eprints.whiterose.ac.uk/id/eprint/139116/), and which causes which is not known | left out |

## What the studies say

Read on 2026-12-23, most of them as abstracts. Follow the link before you lean on a number.

- **Game elements help learning a little.** [A review of many studies](https://opus.bibliothek.uni-augsburg.de/opus4/frontdoor/index/index/docId/109056) finds an effect of 0.49 on what is learned and 0.36 on motivation, in standard deviations. Only the first held up
  in the strictest studies.
- **A reward for doing the task can weaken interest in it, and news about how well it went strengthens it:** −0.36 against +0.33 in [a review of 128 studies](https://doi.org/10.1037/0033-2909.125.6.627).
- **More badges are not the answer.** [Two experiments](https://pmc.ncbi.nlm.nih.gov/articles/PMC8916940) in a physics course found no effect of badges and leaderboards on scores, although the students liked them.
- **The new thing wears off.** In [a course of 14 weeks](https://doi.org/10.1186/s41239-021-00314-6) the effect began to fall after about four, fell for two to six, and then came part of the way back.
- **Marking your own work teaches.** In [a review](https://scholars.duke.edu/publication/1241756) of grades 3 to 12, pupils who did scored 0.34 standard deviations higher on later tests, and their marks went with the teacher's (r = 0.67).
- **The answer does not have to come at once for the learning.** [38 college classes](https://ifp.nyu.edu/2021/journal-article-abstracts/manyclasses-1-assessing-the-generalizable-effect-of-immediate-feedback-versus-delayed-feedback-across-many-college-classes/) showed no difference
  between feedback at once and a few days later. It is wanted here because it makes the next question start.
- **How hard?** A school program that serves more than 200,000 children picks questions that [a child gets right three times in four](https://www.mdpi.com/2079-3200/6/1/14). The often quoted 85% comes from [a model](https://pmc.ncbi.nlm.nih.gov/articles/PMC6831579/), not from people.
- **Long sittings get worse.** In [an online course](https://pmc.ncbi.nlm.nih.gov/articles/PMC5607124) accuracy began to fall after about 28 minutes, and was 4 to 5% below its best after 50. League players [also do worse as a session goes on](https://doi.org/10.1098/rsos.180329), the experienced ones less so.
- **What people look for in a game** is [to choose, to get better, and to be with others](https://www.rochester.edu/news/printable.php?id=2719).

## What follows for a new feature

1. **Bring the result nearer before you add a reward.** XP and badges are enough. A new feature should tell the learner something true about their work, sooner or more clearly than now.
2. **One question is one match:** 10 to 20 minutes, a result, and a clean place to stop.
3. **A loss gives something:** the line that went wrong, and a date for the rematch.
4. **Fair, not easy.** L4 means a problem that you have not seen before, so some of them have to beat you.
5. **Give it an end.** Say what the session gave, and what comes next. Then let go.
6. **Judge it after six weeks,** not after one, and take it out when nobody uses it.

## Ideas that were looked at

So that nobody has to think them through twice. A new reason is a good reason to open one again.

| Idea | Verdict | Why, and the smallest version |
|---|---|---|
| Choose one of three questions | later | [Choosing helps](https://doi.org/10.1037/0033-2909.134.2.270), and too much of it leads to what is comfortable. Once a sheet at most: three cards for the first question, with minutes and paper, never the topic |
| A friend on the same sheet | try it by hand first | Being with others is one of the three things that people look for, and no program can stand in for a real person. Work the same questions at the same time, then explain to each other the one that you lost. No scores. If two evenings go well, a button that copies the names of the questions |
| New rules every week | no | XP is worked out again from the whole history, so a rule cannot change by the week. A week with its own character is a row in `game/weekly.json` |
| A card for each topic, in your own words | later | Good for L3: one line, "the picture that stays", next to the map's own. It makes nobody start a session |
| Two topics as your mains | later | A road to L5 for two chosen topics, once some hold L4 |
| A surprise after a sheet | no | Chance is the trick to leave out. One link of the map, "this also gives you ...", on the panel that ends a session would do |
| Redo a lost question from the line that went wrong | in | A rule of [the result at once](../game/features/result-at-once.md) |
| Prizes for a limited time | no | They work by the fear of missing something, and a missed day is a rest day |
