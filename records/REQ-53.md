---
id: REQ-53
title: Store active work records under refs/loom/work/<ID> and materialize records/<ID>.md on merge (with lazy import)
---
# REQ-53 Store active work records under refs/loom/work/<ID> and materialize records/<ID>.md on merge (with lazy import): work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-53 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Added loomkit/ledger/work_ref.py and updated work.py, merge.py, own_branch.py, edit.py, batch.py, show.py, export.py, enter.py, ledger.py, modules/playable-acceptance/tools/acceptance.py, and design/two-histories.md so active work records live under refs/loom/work/<ID>, lazily import legacy records/<ID>.md, materialize into records/<ID>.md on merge, archive on drop, and sync via ledger sync / enter

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-14 All 3 new REQ-53 scenarios, 5 updated legacy scenarios, and 2 REQ-52 batch scenarios pass via scenarios/run
- 2026-12-14 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

