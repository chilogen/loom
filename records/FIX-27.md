---
id: FIX-27
title: loom snag send fails with HTTP 404 because gh api search/issues omits -X GET
---
# FIX-27 loom snag send fails with HTTP 404 because gh api search/issues omits -X GET: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-27 -->

## Changes <!-- @changes -->
- Updated core/tools/snag.py:search() to pass -X GET to gh api search/issues, added ensure_label() to create the loom:snag label via gh label create --force before gh issue create, and promoted scenarios/snag-send-uses-get-search-and-ensures-label.py from scenarios/todo/.

## Results <!-- @results -->
- 2026-11-29 ./scenarios/run scenarios/snag-*.py < /dev/null passed all 6 scenarios in 18.6s (including snag-send-uses-get-search-and-ensures-label).
- 2026-11-29 Acceptance passed (`scenarios/run`, run by the program on landing)
