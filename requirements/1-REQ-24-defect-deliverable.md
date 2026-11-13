---
id: REQ-24
title: A defect found during work has its own deliverable
status: wanted
priority: high
about: [defect, gate]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-13
updated: 2026-11-13
---

# REQ-24 A defect found during work has its own deliverable

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13

Current state: the framework practice has only requirements (REQ). A defect found while doing something else, where the code doesn't do what a confirmed design or approved scenario already says, has nowhere to be posted, so it lives only in the conversation and is lost when the session ends. Its options today don't fit: fix it on the spot (no trace in the ledger, and a new guarding scenario still needs human approval anyway), open a REQ (two human gates to re-judge something already judged), or a SNAG (meant for a project stuck on the engine, handed upstream).

Wanted: a defect can be posted in one command, from any role and any session, without stopping for a human. It names the design section or scenario it violates and how to reproduce it; that pointer is what makes a design gate unnecessary, and it is also how to find which requirement caused it, since `git blame` can't find what a requirement forgot to change. If the design itself is unclear, it isn't a defect: it goes back to a requirement.

First instance: `outdated()` in `loomkit/ledger/gates.py` returns only the first gate whose basis changed. When a requirement's design and scenarios both change after approval, `./loom next human` shows only "Confirm design"; "Approve scenarios" appears only after the design is confirmed again. It violates the gate declarations in `project/extensions/loom-dev/module.toml` ("if the scenarios change later, this card shows up again"). Found 2026-11-13 while revising REQ-2. Its cause is an omission: `return g` was written when a transition had one gate, and REQ-1 added the second gate without changing it.

Order: after REQ-2 is done (quantuzo).

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-13 不需要改吧，我记得，以后再说，反正也没有什么影响。这个现象是不是暴露出了另一个问题，我们只有REQ，没有FIX (quantuzo)
- 2026-11-13 但是问题是，之后需求多了，能找出来是那个需求造成的bug吗 (quantuzo)
- 2026-11-13 可以记一个FIX需求的需求吧哈哈，优先级也是高，等我们吧需求2实现完成后就做这个 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
