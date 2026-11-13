---
id: REQ-23
title: Complex project maintenance has one clear, predictable Loom workflow
status: wanted
priority: high
about: [workflow, requirement, ledger]
owner:
design_by:
scenarios_by:
from: []
created: 2026-11-13
updated: 2026-11-13
---

# REQ-23 Complex project maintenance has one clear, predictable Loom workflow

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-13

Current state:
- Loom supports real development complexity—human judgments, scenarios, multiple Agents, claims, offline ledger synchronization, and traceability between requirements and implementation—but these internal mechanisms also appear in routine maintenance.
- Requirement content, lifecycle, collaboration state, and Git/ledger storage are coupled: a simple edit can claim work or advance status; one human intention becomes several low-level ledger commits; correcting a mistake or understanding how the ledger points to main requires knowledge of internal refs and commit hashes.
- Repeated large changes have added expressive power without consistently making the ordinary workflow feel clear and smooth.

What's wanted:
- Maintaining a project through Loom has one clear, predictable path from raising and refining a requirement through starting, completing, closing, or replacing it. Routine work stays simple while genuinely complex collaboration and recovery cases remain supported when they arise.
- Editing requirement content does not silently start work or change lifecycle state. Each meaningful user intention is applied atomically, with its effects visible and understandable; operational details do not make the human-facing history noisy.
- The relationship among a requirement, the ledger, and its implementation on main is easy to understand and remains traceable without users having to manage Git refs or commit hashes themselves.
- Improve the existing workflow without presuming another broad rewrite or adding mechanisms merely to cover symptoms; the design should decide the smallest coherent change that produces a smooth experience.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->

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
