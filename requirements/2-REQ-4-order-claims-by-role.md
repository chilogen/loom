---
id: REQ-4
title: An order taken for the wrong role shouldn't claim the task
status: wanted
priority: mid
about: [order, claim, role]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-12
---

# REQ-4 An order taken for the wrong role shouldn't claim the task

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

Taking an order is claiming, currently regardless of role: running `./loom order TASK-x --as reviewer` on a task in `todo` claims it as `owner: reviewer` and sets it `doing`. `./loom run` doesn't dispatch like that; it only happens when someone takes the wrong order by hand. The engine doesn't know roles, so which role can claim what must be declared by modules, and how to declare it hasn't been thought out.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

