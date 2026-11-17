---
id: REQ-36
title: The framework repository stands on dev; loom-dev keeps only what is Loom's own
status: wanted
priority:
about: [practice, module, acceptance]
owner:
design_by:
scenarios_by:
from: [REQ-34]
created: 2026-11-17
updated: 2026-11-17
depends_on: REQ-33
---

# REQ-36 The framework repository stands on dev; loom-dev keeps only what is Loom's own

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Split out of REQ-34 on quantuzo's decision (REQ-34#Q-1).

Current state: this repository declares the requirement in its own project extension, loom-dev, which mixes what every software project needs with what only Loom needs.

Wanted: this repository uses the upstream dev released by REQ-33 for its requirements, with `scenarios/run` as its acceptance setting; loom-dev keeps only what is Loom's own. Day-to-day work here looks the same as today, and every protection it has today still holds.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

