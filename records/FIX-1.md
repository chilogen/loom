---
id: FIX-1
title: When both of a requirement's approvals go stale, only Confirm design reappears
---
# FIX-1 When both of a requirement's approvals go stale, only Confirm design reappears: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-1 -->

## Changes <!-- @changes -->
- All stale approvals now reappear together in human judgment cards, and check emits a warning for every stale gate; downstream holds remain in force while any approval is stale. Translated the already approved shell guard one-to-one to Python and activated it, preserving the approved headers, steps and assertions.

## Results <!-- @results -->
- 2026-11-14 The translated approved guard failed before the fix because Approve scenarios was missing. After the fix, stale-approvals-all-reappear and judgment-binds-version both pass through scenarios/run. Legacy FIX-1 draft commits replayed a shell guard after REQ-29; recorded as FIX-6 and translated here. Final full acceptance follows on status=fixed.
- 2026-11-14 The first full run caught a core defect-creation hook still comparing outdated() with None. Updated that facade caller to the new empty-list contract; all six defect lifecycle scenarios now pass. Full final acceptance is rerun on the corrected committed tree.
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)
