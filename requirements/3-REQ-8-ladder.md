---
id: REQ-8
title: Every constraint lands at the lowest level the environment can support
status: wanted
priority: low
about: [rule, constraint]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-12
---

# REQ-8 Every constraint lands at the lowest level the environment can support

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

In the design each constraint is declared only once, landing at one of three levels by the harness's capabilities: absent, blocked, told. Currently constraints are written separately in rules and docs, with no unified declaration, and you can't read off which level each constraint lands at in some harness.

Under "Trust first", blocking goes only as far as nobody walking into it by accident, so this item isn't urgent.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
See `design/posting.md` "A ladder".

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

