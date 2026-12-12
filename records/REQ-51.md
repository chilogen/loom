---
id: REQ-51
title: Work records resolve to the deliverable's own worktree by ID, creating it when active and refusing once finished
---
# REQ-51 Work records resolve to the deliverable's own worktree by ID, creating it when active and refusing once finished: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-51 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-12-13 developer: Forwarded order.py takeover transfer details into claim() so same-role order --takeover logs its takeover thought into the deliverable's worktree rather than skipping it when by_order=True

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Resolved work-record writes and reads by deliverable ID to the deliverable's own worktree (auto-creating for active merge-declaring deliverables, refusing once terminal/merged, printing target path on cross-worktree writes, and skipping work-record takeover logs during offline replay)

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-13 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

