---
id: FIX-4
title: A fixed defect keeps its priority number in the file name instead of sinking to tier 5
---
# FIX-4 A fixed defect keeps its priority number in the file name instead of sinking to tier 5: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-4 -->

## Changes <!-- @changes -->
- File naming and check now use each kind's declared terminal statuses: first terminal sinks to tier 5 and later terminal statuses to tier 6; unfinished deliverables retain human priority ordering.
- Updated the example's triaged BUILD-1 filename from tier 4 to tier 5 under the declared-terminal rule, and moved the approved guard unchanged from todo into the active suite.

## Results <!-- @results -->
- 2026-11-14 Before the fix, the approved terminal-statuses-sink guard fails because bundled BUILD-1 has no numeric prefix. After the product change, priority-by-human, defect-fixed-guarded and defect-dropped-by-human pass; git diff --check passes. The approved guard still stops at the same bundled fixture assertion (BUILD-1-v0-1-0.md), which is FIX-5. Full acceptance and status=fixed await FIX-5; the approved guard is unchanged.
- 2026-11-14 After FIX-5 repaired the fixture prefixes, the approved terminal-statuses-sink scenario passes under scenarios/run. The guard's contents remain unchanged. The full suite will run on the final committed tree when setting status=fixed.
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)
