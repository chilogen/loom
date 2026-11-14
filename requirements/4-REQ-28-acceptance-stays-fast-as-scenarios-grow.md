---
id: REQ-28
title: Acceptance stays fast as scenarios grow
status: wanted
priority:
about: [scenario, acceptance]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-14
updated: 2026-11-14
---

# REQ-28 Acceptance stays fast as scenarios grow

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14

Current state: `scenarios/run` runs the 48 scenarios one after another, so a full run takes several minutes. Each scenario rebuilds its whole world from scratch. Every scenario builds the example project, though only 12 use it, and 21 each copy, initialise and set up a fresh framework repository; one simple framework scenario takes about 2.4 s, of which `loom init` is 0.35 s. The same code is also verified twice: `done` runs the full suite, and cutting a version (`./loom upgrade`) runs it again on an identical tree. Every new requirement adds scenarios, so this keeps growing. Nothing records how long each scenario takes or which ones have ever caught a regression, so a later decision about which scenarios matter most would be a guess.

Wanted: a full acceptance run stays short as scenarios accumulate, without weakening "it reaches done only when all scenarios pass". The facts needed for any later decision about splitting scenarios into tiers are recorded from now on.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

