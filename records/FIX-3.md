---
id: FIX-3
title: The page keeps running the engine it started with after the lock moves
---
# FIX-3 The page keeps running the engine it started with after the lock moves: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-3 -->

## Changes <!-- @changes -->
- Each page GET/POST compares the selected engine with the startup selection, resolving latest tags; a changed engine refuses with HTTP 409 before registry/ledger access and asks for ./loom open. Reopening explicitly replaces the stale server. The approved shell guard was equivalently migrated to scenarios/page-follows-lock.py, preserving all three approval headers and all behavioral assertions; its historical Guard path remains the original approval basis.

## Results <!-- @results -->
- 2026-11-14 Approved guard failed before the fix because GET /judgments still returned 200 after upgrade. After the fix, page-follows-lock, page-data-is-cli-data, page-offline and page-work-record all pass via scenarios/run; git diff --check passes.
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)
