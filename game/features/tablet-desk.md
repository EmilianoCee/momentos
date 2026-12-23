# Feature: The desk on a tablet

```json feature
{
  "id": "tablet-desk",
  "title": "The desk on a tablet",
  "status": "parked",
  "size": "L",
  "needs": [
    "paper-sheets"
  ],
  "files": [
    "scripts/game.py",
    "game/page/desk.js"
  ]
}
```

## Purpose

Fewer steps between the sheet and the pencil. Today: save the worksheet as a PDF, send it to the tablet, write on it, export it, send it back, drop it on the page.

## What the learner sees

Depends on the way that is chosen below. Today: A.

## Rules

Decided on 2026-12-23: **A, as now.** Sending the file by hand works well enough. Come back to this when it stops doing so, for example when a sheet is given up because of the transfer.

The three ways:

- **A. As now,** with AirDrop both ways. Nothing to build and nothing to secure. About four taps each way.
- **B. A folder that both see,** such as one in iCloud Drive. The program puts the worksheet there when a sheet is dealt, and offers any new PDF in it as the work for the open sheet. One tap each way. It needs the path
  of one folder, in the learner's profile, and reads nothing else.
- **C. The page itself on the tablet,** over the home network. No files at all, and the clock runs beside the pencil. The program would then answer to other machines. That needs a one-time code to pair a device, an
  address that only the home network can reach, and care on a campus network, where everyone can.

If it comes back, take B. C is worth its risk only if the clock on the tablet matters.

## Data

For B: `inbox` in the JSON block of the profile, a path. A scan that is taken from it is copied to `learner/scans/<sheet>/`, and the original is left alone.

## Steps

For B, if it is ever chosen:

1. Read `inbox` in `scripts/sheet.py`. When the folder is not there, say so on the desk and go on. It must not go into `Game.problems`: `can_write` refuses everything while that list has a line in it.
2. The worksheet has to become a PDF without a click. The browser can print to one only by hand, so build the pages from the question pictures with `sips` and `pdfunite`, or keep that click and build only the way back.
3. In the state, list the PDF files in the folder that are newer than the open sheet as `inbox: [{name, date}]`. Send names only. Put them into `stamp()`
   as well, or the page never notices a new file.
4. On the desk, show them above the drop zone, each with a button "this is my work". It posts the name, and the program copies the file after the same checks as an upload.
5. Never delete or move a file in the folder.

## Checks

- A name with a slash or a dot-dot in it is refused. So is a file that is not a PDF or a picture inside.

## Done means

- A PDF saved to the folder on the tablet appears on the desk within ten seconds of syncing.
