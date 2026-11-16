---
id: FIX-18
title: A refused order still prepares the deliverable's workspace: it rebases the branch, attaches jitr and runs workspace:ready before finding the order is taken
---
# FIX-18 A refused order still prepares the deliverable's workspace: it rebases the branch, attaches jitr and runs workspace:ready before finding the order is taken: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-18 -->

## Thoughts <!-- @thoughts -->
- 2026-11-17 developer: Guard approval (scenario_by=quantuzo) posted by proxy on quantuzo's instruction of 2026-11-17, relayed by the coordinator: approve the design and guarding scenario on their behalf.

## Changes <!-- @changes -->
- loomkit/commands/order.py: the read-only take-ability check (active order, --takeover, stale_after) is factored out of issue() into takeable(); cmd_order runs it before enter() prepares the workspace, and issue() re-checks it inside the ledger transaction. A failed preparation still claims nothing. Guard scenario moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
- 2026-11-17 scenarios/run refused-order-leaves-workspace order-workspace stale-order-rejected enter-workspace-recovery workspace-rules-delivered: 5 PASS. Guard failed on unfixed source at the worktree HEAD check.
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)
