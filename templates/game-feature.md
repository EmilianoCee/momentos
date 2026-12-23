# Feature: <its name>

<!-- Copy this file to game/features/<id>.md. Replace everything in angle brackets, and delete these comments.
     docs/game-framework.md explains the fields. A spec leaves no choice open: whoever builds it has not read the
     conversation that led to it. -->

```json feature
{
  "id": "<kebab-case-id, the same as the file name>",
  "title": "<its name>",
  "status": "planned",
  "order": 1,
  "size": "M",
  "needs": ["<id of a feature it rests on>"],
  "files": ["<each file it will add or change>"]
}
```

## Purpose

<What it is for, in two or three sentences. Say what the learner can do afterwards that they cannot do now.>

## What the learner sees

<The screens and the words, in the order they meet them.>

## Rules

<Every rule, with its number. A rule that pays XP, or counts toward a challenge, says what line of evidence it reads.>

## Data

<What is read. What is written: which file, which fields, who writes it, and what happens to old lines.>

## Steps

1. <One change that can be tested by itself. Name the file and the function.>

## Checks

- <A command, and what it must print.>

## Done means

- <Something another person could check without asking you.>
