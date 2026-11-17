---
id: REQ-37
title: A defect can't be worked on before its guarding scenario is approved
status: wanted
priority:
about: [defect, gate]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# REQ-37 A defect can't be worked on before its guarding scenario is approved

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Today a defect goes open → fixed / dropped, and the "Approve guarding scenario" gate sits on open → fixed. The engine looks at the approval only when the fix is finished, so an Agent can write the fix before any human approved what guards it — FIX-19 was fixed that way. Requirements don't have this problem: their two gates sit on wanted → building, so the step that starts the work is refused until a human has judged.

Wanted: a defect can't be worked on before its guarding scenario is approved. The human's direction: add a `fixing` status, so a defect goes open → fixing → fixed, with the guard gate on open → fixing.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

