# Feature: Claude without the copy and paste

```json feature
{
  "id": "ask-claude",
  "title": "Claude without the copy and paste",
  "status": "decide",
  "size": "M",
  "needs": [
    "grading-scans",
    "ladders",
    "play-button"
  ],
  "files": [
    "scripts/game.py",
    "game/page/desk.js",
    "game/page/practice.js",
    "docs/game.md"
  ]
}
```

## Purpose

Take the waiting out of the loop. Two steps need Claude: the ladder before a sheet, and the grade after it. For each, the learner now copies words from the page, opens Claude, pastes them, and comes back later. No other step
of the game has a queue.

## What the learner sees

Depends on the answer below. In each case the page shows what waits for Claude and what has come back.

## Rules

The question for the learner: **may the game's work for Claude start without you?**

- **A. No, as now.** Nothing runs that the learner did not start. Every sheet costs a trip to Claude and back.
- **B. Once a day, by a scheduled task** in the Claude desktop app: it grades the sheets that wait, and fills the shelf. No code, and it can be switched off in the app. It runs while the app is open and the computer is awake, and
  otherwise the next time the app opens. It uses the plan's allowance on every day on which it finds work.
- **C. By a button on the page,** which starts Claude Code in the background. The grade comes back while the problem is still fresh. It needs the `claude` command on the machine, and care, because a web page could then start an agent.

The recommendation is B, and C only if the evening turns out to be too late.

For B and C:

1. It only grades sheets that were handed in and have their pages. It writes ladders only until the shelf holds four questions (`stock.shelf`), and only for those that `sheet.py next` names. With four on the shelf it writes none.
2. A line that cannot be read is not guessed. The sheet is then left ungraded, and the report of the run says which line it is.
3. It commits nothing to the shared repo, and writes only through `scripts/sheet.py` and into `learner/ladders/`.
4. With nothing to do, it stops at once.

## Data

Nothing new. The evidence says who graded, in `by`.

## Steps

For B, once it is chosen:

1. In `Game.questions` in `scripts/game.py`, give `sheets_to_grade` while a boss fight is open too. Today it is left out then, and the task would think that there is nothing to do. Add the size of the shelf to the same answer.
2. Write the words of the task: the path of the repo, `python3 scripts/game.py questions`, the `grade` skill for each sheet that it names, then `python3 scripts/sheet.py next` with as many as the shelf lacks and the `sheet` skill, and
   the four rules above. Show the learner the words and the hour before the task is made.
3. Make the task in the app with them. Run it once by hand on a day with a sheet to grade, and read what it did.
4. Say in `docs/game.md`, under "Who does what", that a task can do these two steps, and how to switch it off.

For C, once it is chosen:

1. Add `POST /api/claude` with one of two fixed words, `grade` or `ladders`. The command line and the list of tools it may use are fixed in the program. No text from the page goes into them.
2. One run at a time, with a time limit. Its state (running, done, failed and the last line) goes into the state of the page, and into `stamp()`: the page draws again only when the stamp has changed.
3. When there is no `claude` command, the buttons copy the words, as now.

## Checks

- For B: a day with nothing to do costs one short run and changes no file.
- For C: a request from another site is refused, and so is a word that is neither of the two.

## Done means

- A sheet that was handed in with its pages has its grade the next morning, or a sentence that says why not.
- There are at least four questions on the shelf each morning.
