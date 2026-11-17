---
id: REQ-40
title: Team memory: knowledge that holds for teammates is visible to all and reviewable, not kept in one person's harness memory
status: wanted
priority: low
about: []
owner:
design_by:
scenarios_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# REQ-40 Team memory: knowledge that holds for teammates is visible to all and reviewable, not kept in one person's harness memory

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Knowledge an Agent learns that holds for teammates, other machines and other harnesses must not live in one person's harness memory: there nobody else sees it, nothing reviews it, and nobody notices when it goes stale (2026-11-17: a "shared checkout" memory and a "scenario runs are expensive" memory sat outdated in one local memory directory after FIX-18 and REQ-28 had made them obsolete). Wanted: a mechanism where team knowledge is visible to everyone and reviewable, and personal preferences stay personal.

One direction raised (not decided): hook the harness's memory writes (jitr already intercepts them by path), let the memory declare personal or team scope, write team memory into the project (the ledger, which needs no landing) and load it back into every Agent's context.

Priority low, decided by quantuzo: making team memory visible and reviewable is a complex mechanism (scope declaration, where it lives, loading it back, human confirmation, every harness), while today the gap costs little — the few team-valid lessons can still be written into the project by hand through a requirement's design.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-17 Team memory needs a mechanism everyone can see and review, but that is complex; record it as a requirement with low priority, and record why it is low.

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each by its file name alone (no directory: moving it changes nothing approved), with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

