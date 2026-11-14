---
id: FIX-5
title: The bundled weave example's ledger files lack the number prefix, and fresh-game passes while checking nothing
---
# FIX-5 The bundled weave example's ledger files lack the number prefix, and fresh-game passes while checking nothing: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-5 -->

## Thoughts <!-- @thoughts -->
- 2026-11-14 developer: The approved guard failed before the fix with 7 file-name errors. FIX-4's terminal-status rule is not on main yet: keep BUILD-1 at tier 4 under the current engine, and FIX-4 will migrate it to tier 5 when its engine change lands.

## Changes <!-- @changes -->
- Added the current engine's numeric prefixes to all seven bundled example ledger files; fresh-game now checks the actual EXAMPLE project through ex(check), rather than an unconfigured source directory. Activated the already approved example-checks-clean guard.

## Results <!-- @results -->
- 2026-11-14 Before fix: scenarios/run scenarios/todo/example-checks-clean.py failed with 7 filename errors. After fix: scenarios/run example-checks-clean fresh-game passed both scenarios, with the guard requiring 7 deliverables and 0 errors.
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)
