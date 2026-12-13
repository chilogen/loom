---
id: REQ-52
title: Support transactional batch ledger writes via ./loom batch to avoid per-command remote sync round-trips
---
# REQ-52 Support transactional batch ledger writes via ./loom batch to avoid per-command remote sync round-trips: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-52 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Added ./loom batch (loomkit/commands/batch.py, registered in loom.py) supporting JSON array and NDJSON stdin for add, write, set, and resolve in one atomic ledger transaction (single commit + single remote push, LOOM_ORDER enforcement, worktree records/ rollback on error or push-rejection retry, and offline replay via Loom-Command/Loom-Input)
- Split loomkit/ledger/branch.py into branch.py, identity.py, replay.py, and snapshot.py (each <= 300 lines) and added atomic=True rollback support to Ledger.write

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-13 scenarios/run batch-single-commit-and-push batch-atomic-rollback-and-order ledger-offline-replay work-record-resolves-to-worktree all passed
- 2026-12-13 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

