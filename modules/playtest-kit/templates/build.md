---
id: {{id}}
title: {{title}}
status: building
from: {{from}}
version: {{title}}
commit:
owner:
triaged_by:
created: {{date}}
updated: {{date}}
---

# {{id}} {{title}}

<!-- A playable version of one commit on main. building → ready (playable) → feedback ⟨triage gate⟩ → triaged; broken.
     commit: the commit on main it was built from; it must be on main to become ready, and is fixed from then on.
     A judgment about this build says nothing about another: a later commit is a new build. -->

## Get and run <!-- @run -->
<!-- Build artifact location, platform, how to launch, debug switches. -->

## Change summary <!-- @changes -->
<!-- Changes players can notice compared with the previous build. -->

## Known issues <!-- @known-issues -->
none

## Playtest focus <!-- @focus -->
<!-- What this playtest should find out, written as questions about what players do and feel. -->

## Observations <!-- @observations -->
<!-- One line per playtest session, naming the commit actually played: ./loom add <BUILD> observation commit=<commit> by=<playtester> text="…"
     Keep people's own words; longer notes go in the playtest log below. -->

## Playtest log <!-- @sessions -->
<!-- One level-3 heading per playtest session: ### playtester · date · setting. Time + behavior + their words, ratings, recording path. -->

## Feedback <!-- @feedback -->
<!-- One per line: ./loom add <BUILD> fb severity=critical|major|minor text="…"
     Where each goes is a human's triage, written at the end of the line: → FIX-x / REQ-x (new defect or requirement, ./loom new … --from <BUILD>#FB-n) / → ignore: reason -->
