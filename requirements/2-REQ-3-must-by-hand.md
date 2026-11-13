---
id: REQ-3
title: A project can require certain judgments to be made by hand
status: wanted
priority: mid
about: [gate, judgment]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-12
---

# REQ-3 A project can require certain judgments to be made by hand

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

Currently every gate has two paths: a human approves by hand on the page, or an Agent posts by proxy with `LOOM_GATE_BY`. The ledger records which one, but a project has no way to require that a gate accept only by hand.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
See `design/posting.md` "Doing and judging each have their own entry".

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

