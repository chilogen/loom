---
id: REQ-1
title: dash and parry
status: done
priority:
about: []
owner: developer
design_by: director
scenarios_by: director
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
basis_design: 3d28acaaf562aecf
basis_scenarios: aeec86eb4a2e1525
merged: main@14c40550a146
---

# REQ-1 dash and parry

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped (decided_by: the human who decided). Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Dashing into a bullet at the right moment parries it and sends it back.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-17 dashing through bullets should feel daring, not safe (director)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections of a longer design document. What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
A dash covers 3 tiles in 0.2 s; touching a bullet inside the 0.15 s window at its start parries it and reverses it.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it, in the form this project accepts work: one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- a dash moves 3 tiles; a bullet met inside the window is parried and flies back (automated test)

