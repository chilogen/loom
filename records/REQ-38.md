---
id: REQ-38
title: Retire the # Approved: header in scenario files
---
# REQ-38 Retire the # Approved: header in scenario files: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-38 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-17 developer: The human's decision reached me relayed by the coordinating agent, not in the human's own words, so it is a thought here, not said. Counted on main: 92 files with '# Approved:' (62 named, 29 blank, 1 'awaiting human confirmation'), one '# Proposed: awaiting human approval', two with no third header. Only the scenario-human rule, its generated jitr unit and loom-dev's reconcile ask for it. ./loom trace on a scenario file already lists the deliverables that landed it. Dropped: a scenario or check asserting the header is gone (the human ruled it out); a new command answering 'who approved this file' (trace + show already answer it).

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Scenario files carried a hand-copied '# Approved:' header (92 files, plus one '# Proposed:'); now they carry only '# Scenario:' and '# Checks:'. The scenario-human rule no longer tells anyone to write a name into the file (its Format names two headers), and loom-dev no longer adds a checkpoint reconcile line asking for it. The generated jitr unit and pack were regenerated with the workspace engine (python3 loom.py --root . sync). Grep of the repository outside records/ and .ledger found no other instruction to write the header: guides, roles, dev, core and the FIX-19/REQ-37 text don't mention it.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-17 Sampled individually: failed-step-names-itself, scenarios-listed-by-name, done-one-commit, framework-stands-on-dev all pass (9.2s). No scenario file under scenarios/ has an Approved/Proposed header line left.
- 2026-11-17 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

