---
id: FIX-29
title: snag receive drops the GitHub issue handoff body instead of writing its sections into the local received snag
---
# FIX-29 snag receive drops the GitHub issue handoff body instead of writing its sections into the local received snag: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-29 -->

## Results <!-- @results -->
- 2026-12-13 Guarding scenario snag-receive-imports-handoff-body-sections.py written in scenarios/todo/ and verified failing before fix via scenarios/run (0.8s): received snag SNAG-11111111-1111-4111-8111-111111111111 had empty @doing section after ./loom snag receive.
- 2026-12-13 Moved snag-receive-imports-handoff-body-sections.py to scenarios/ and verified all 10 snag scenarios pass via scenarios/run (22.4s).
- 2026-12-13 Acceptance passed (`scenarios/run`, run by the program on landing)

## Changes <!-- @changes -->
- Split core/tools/snag.py into snag_gh.py, snag_body.py, snag_sync.py, and snag.py (each <= 230 lines) and updated receive() to parse GitHub handoff body sections and write/refresh them on received snags.
