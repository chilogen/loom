---
id: REQ-25
title: A module can extend a kind another module declares
status: wanted
priority: high
about: [kind, module, defect]
owner:
design_by:
scenarios_by:
from: [REQ-24]
created: 2026-11-13
updated: 2026-11-14
---

# REQ-25 A module can extend a kind another module declares

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13 (while designing REQ-24)

Current state: a kind belongs only to the module that declares it. Other modules can attach gates, hooks, inbox lines and entries to it (REQ-24 makes an entry bring its own section), but they can't add free-text sections, required fields or sections per status, a claim or a merge. So when core declares a kind every practice shares (the defect in REQ-24), a practice can't add what it alone needs, such as loom-dev's "a fixed defect merges into main as one commit".

Wanted: a practice can extend a kind declared by core or another module with what only it needs (sections, entry conditions, merge, claim), without copying the kind or making the declaring module know the practice.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-13 为什么是留待处理，而不是直接记一个需求 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

