# momentos: rules for every agent

momentos is a shared store of intuition for maths, physics, signals, systems and circuits, and a system for
reaching mastery of them with evidence. The content (map, tools, plans, curricula, rubrics) is shared. Each
learner's levels and history are their own and are never in the shared repo.

If you have read nothing else, read [docs/charter.md](docs/charter.md) (one page). This file is the single source
of the rules. `CLAUDE.md` only imports it.

## If you are asked to do X, read Y

| You are asked to | Read first | Then follow the skill |
|---|---|---|
| teach or explain a topic | `prompts/learning-preprompt.md`, `learner/profile.md` | `record-evidence` when the session ends |
| quiz: "quiz me EE 120", "quiz me convolution", "review" | `docs/quiz-protocol.md` | `quiz` |
| prepare for an exam: "exam prep EE 105 FINAL" | `docs/quiz-protocol.md` | `exam-prep` |
| write a study chapter: "write a chapter on sampling" | `templates/chapter.md`, `docs/learner-record.md` | `write-chapter` |
| report progress: "where am I" | `docs/levels.md` | `where-am-i` |
| play: "check in", "play my challenges", "boss fight" | `docs/game.md`, `docs/quiz-protocol.md` | `play` |
| give practice problems on paper: "give me a sheet", "write the ladders", "fill the shelf", "my next ranked questions" | `docs/sheets.md` | `sheet` |
| grade handwritten work: "grade my sheet", or a scan | `docs/sheets.md`, `docs/quiz-protocol.md` | `grade` |
| load past exams, homework or discussions into the pool | `docs/sheets.md`, `docs/curricula.md` | `load-questions` |
| build or change a part of the game: "build the next game feature", "add a badge" | `docs/game-framework.md`, the feature's page in `game/features/` | `build-game-feature` |
| start a record for a new learner, or place them | `docs/learner-record.md` | `onboard` |
| record an evidence block pasted from a chat or a tool | `docs/learner-record.md` | `record-evidence` |
| add a topic or a link to the map | `docs/map.md` | `add-topic` |
| write a plan: "write the next plan" | `docs/plans.md`, `plans/BACKLOG.md` | `write-plan` |
| add a drill: "add drills on convolution" | `docs/drills.md` | none: it ends with `python3 scripts/check.py drills` |
| build a tool: "build the next tool" | `docs/tools.md`, the plan itself | `build-tool` |
| add a course, or extend a curriculum | `docs/curricula.md` | `add-course` |
| continue building the repo: "what's next", "carry on" | `docs/roadmap.md` | the skill the task names |
| add a learner's own courses | `prompts/add-my-courses.md` | `add-course` |
| change how the repo itself works | `docs/decisions/` | none: write a new decision record |

Skills are plain markdown in `.claude/skills/<name>/SKILL.md`. Each gives its steps, its checks and what done
looks like. An agent that cannot load skills reads the file and follows it.

## Hard rules

1. **A tool is one file.** No dependencies, no `fetch`, no ES modules, nothing loaded from another file. It must
   work opened from disk and in a preview that shows a single file. Wrap storage in try/catch.
2. **The house style is not edited in a tool.** Change it in `templates/tool-template.html`, then run
   `python3 scripts/sync-house-style.py`.
3. **Color is for quantities.** One color per quantity (`--c1` to `--c4`), the same in the figure, the numbers
   and the prose. Controls stay neutral.
4. **`j` is the imaginary unit, everywhere,** including content for courses that write `i`.
5. **Units on every number.** Define each symbol once.
6. **Keyboard works wherever the pointer does. Respect `prefers-reduced-motion`.** Do not redraw when nothing moves.
7. **Maths lives in the tool's `maths` block,** as plain functions with no DOM, tested by its check cases.
8. **Never claim a check that was not made.** No `Checked:` line, and no check case in a plan, for something that
   was not computed by a script you ran.
9. **Nothing is copied from `course-materials/` or `course-survey/` into a tracked file.** No problem text, no
   figures, no solutions, no reader prose. Concept names, chapter titles and question identifiers are fine.
   Questions are always written fresh. One exception: a paper sheet deals the learner's own past papers, by
   identifier, on their own machine (`docs/sheets.md`). Their text, pictures and ladders stay in the untracked folders.
10. **No personal details in tracked files.** A learner is a handle. Everything about one learner lives in `learner/`.
11. **Never set a level by hand.** Grade one answer against the anchors and record it with
    `python3 scripts/learner.py add`. The script works out the level. XP is the same: `scripts/game.py` works it out
    from the evidence. Never award it, promise it, or write to `learner/game.jsonl`. The same holds for the ranked number (`scripts/ranked.py`).
12. **Never edit a generated file:** the `map-data` block of `index.html`, the tool index in `README.md`,
    `curricula/*.md`, `plans/BACKLOG.md`, `game/BACKLOG.md`, `game/CATALOG.md`, and `state.json`, `levels.js`,
    `progress.md` in `learner/`.
    Edit the source and run `python3 scripts/build.py`.
13. **Before you finish any change:** `python3 scripts/build.py`, then `python3 scripts/check.py`. It must pass.
14. **Write plainly, in American spelling** (color, center, modeling, to practice), with one exception: the word *maths* stays. `python3 scripts/spelling.py` lists what slipped through, and `--fix` changes it. Short sentences. The picture first, then the formula. No hype, and nothing that only
    sounds like an explanation.

## Where things are

| Path | What it holds |
|---|---|
| `index.html` | the knowledge map. Its data block is generated. |
| `game.html`, `game/page/` | the game's page, served by `python3 scripts/game.py play`, or by a double click on `Play.command`. It holds no rules. Format: `docs/game-page.md` |
| `game/` | the challenges and badges as rows of data, one page per feature in `game/features/`, and the generated backlog and catalog |
| `map/<folder>.json` | the map's source: topics, and the links that lead to them. Format: `docs/map.md` |
| `maths/`, `physics/`, `signals/`, `systems/`, `circuits/`, `devices/` | the tools, one folder per area of the map |
| `drills/` | number questions that a script writes and marks, up to L2. Format: `docs/drills.md` |
| `curricula/` | one JSON file per course, a generated readable view, and the course registry |
| `rubrics/<folder>.json` | per-topic level descriptors and question seeds for quizzes |
| `plans/` | one plan per tool, a reference script per plan in `plans/checks/`, and the generated backlog |
| `prompts/` | the learning pre-prompt, and the quiz protocol for a chat with no repo access |
| `templates/` | the starting point for a tool, a game feature, a chapter, and a learner's record |
| `scripts/` | `build.py`, `check.py`, `learner.py`, `drill.py`, `assessed.py`, `sync-house-style.py`, `test-tools.js`, and the game: `game.py`, `gamebase.py`, `quests.py`, `foundations.py`, `sheet.py`, `ranked.py`, `materials.py`, `test-page.js` |
| `docs/` | the charter, the conventions, the decision records, and the roadmap of work left |
| `learner/` | **not in the shared repo.** This checkout's learner record. |
| `course-materials/`, `course-survey/` | **not in the shared repo.** Local course files and notes about them. |

## The learner's record

`learner/` is ignored by git, so search tools that respect `.gitignore` will not find it. Read it by path:
`learner/profile.md` for who the learner is, and `python3 scripts/learner.py report` or `show <topic>` for where
they stand. If `learner/` does not exist, say so and offer the `onboard` skill. Never copy anything from it into a
tracked file.
