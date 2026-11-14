---
id: FIX-2
title: A practice extension depending on a newer core breaks ./loom before the upgrade
---
# FIX-2 A practice extension depending on a newer core breaks ./loom before the upgrade: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-2 -->

## Changes <!-- @changes -->
- Skip gates and inbox lines naming unavailable kinds, report each skipped declaration through check warnings, and generate AGENTS gates from the active registry. Preserve the approved guard as an equivalent Python scenario and activate it.

## Results <!-- @results -->
- 2026-11-14 Approved guard failed before the fix at ./loom next with the unknown widget gate, then passed through scenarios/run after the fix. Python migration preserves the approval header and all original steps and assertions.
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)
