---
id: FIX-28
title: Loom repository snag receive pipeline does not intake upstream snag issues on setup
---
# FIX-28 Loom repository snag receive pipeline does not intake upstream snag issues on setup: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-28 -->

## Changes <!-- @changes -->
- Configured [module.core] snag_repo = "chilogen/loom" in loom.toml so ./loom setup runs core/tools/snag.py receive against chilogen/loom; updated scenarios/lib.py framework() to strip snag_repo in offline framework fixtures so unrelated scenarios do not hit GitHub; moved approved guarding scenario from scenarios/todo/ to scenarios/framework-receives-upstream-snags.py.

## Results <!-- @results -->
- 2026-11-29 2026-11-29 Approved guard PASS (framework-receives-upstream-snags 1.3s). Related framework and snag regression set PASS (9 scenarios in 27.6s): framework-own-engine, framework-stands-on-dev, framework-rules-delivered, snag-receive-uses-an-overlapping-watermark, snag-release-publishes-the-fixed-outcome, snag-send-bounds-duplicate-search, snag-send-recovers-an-uncertain-create, snag-upgrade-follows-duplicate-and-waits-for-acceptance. ./loom sync --check: generated files are up to date.
- 2026-11-29 Acceptance passed (`scenarios/run`, run by the program on landing)
