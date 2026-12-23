# 0018. Paper sheets of real questions

Status: accepted, 2026-12-22.

## Context

Typed answers and drills carry a topic to L2. L3 and L4 ask for reasons, sketches and derivations, and those are done by hand. The learner prepared for finals by working real past questions on paper, with a cue, a hint and a solution folded under
each part, and wants more of that: real questions, their own handwriting, a grade.

The charter says that questions are written fresh, and decision 0013 that tools carry none. That still holds for everything in the shared repo. Past papers are the course's text, and this repo is public.

## Options

- **Fresh questions only.** No question of rights, and no limit. But the learner is examined by people who write in a certain style, and only their papers show it.
- **Put the papers in the repo.** Simple, and not ours to publish.
- **Deal real questions from the learner's own files, on their own machine.** The repo holds the names, the topics and the rules. The text stays where the learner put it.

And for the help: to trust what the learner says about how much of it they used, to read it from the colour of the pen, or to let the page record it.

## Decision

`scripts/sheet.py` deals whole past questions by name. Their pictures are cut from the files in `course-materials/`, which git ignores, and shown by the server to this machine only.

- **A ladder for each part: cue, hint, solution.** Written by an agent, with every number checked by a script. Private, because it follows a paper closely.
- **Lock, then look.** The page records the order. A rung before the lock is help, and one after it is a way to check oneself. Nobody has to remember or confess anything.
- **The grader decides three things a part:** points, the level shown, the first wrong step. The topic, the kind, the aim, the confidence and the help come from the log.
- **Newest papers are kept whole** for a timed run, with the ladders closed. That is the only way to 100% on an exam.
- **A blank part is not evidence.** It costs its points, and says nothing about the topic.
- **One line of evidence a part,** on its main topic. A quiz may split one problem over several topics. A paper has many parts, and each is its own small question.
- **One twist a question,** on what would change if a value moved, or where the idea stops. Past papers seldom ask it, and the level rules need it for L3 and L4.

## Consequences

- How much there is to practise depends on what the learner has collected. A paper has to be indexed before it can be dealt: named, tabled, tagged, cut. The `load-questions` skill does that.
- Someone without the files still gets a sheet. It names the questions, and they bring their own copy.
- The page can be fooled: a solution read somewhere else leaves no trace. It is the learner's own record.
- A grade from a scan takes an agent some minutes. The program never waits for it: the sheet stands as handed in.
