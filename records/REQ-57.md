---
id: REQ-57
title: Reuse trusted playable-acceptance verify results when landing the exact same clean commit
---
# REQ-57 Reuse trusted playable-acceptance verify results when landing the exact same clean commit: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-57 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-12-13 developer: Lesson from scenario drafting: always run drafted scenarios in scenarios/todo/ before asking for human approval so fixture setup (clean main after enable, valid CLI subcommands, exact match checks, distinct forged values) is verified to fail only on the missing feature.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Declared dev:verify-reuse hook point in modules/dev and updated modules/dev/tools/verify.py to reuse validated attestations on exact clean HEAD + command
- Updated modules/playable-acceptance to run [module.dev] verify at acceptance submit, store fixed verify_* fields on ACCEPT-, surface them in acceptor context, and answer dev:verify-reuse only for matching passing ACCEPT- runs
- Added playable-acceptance-submit-verifies-and-reuses-on-done.py and playable-acceptance-verify-reuse-guards-trust.py scenarios and updated playable-acceptance docs

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-14 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

