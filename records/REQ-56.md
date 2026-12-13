---
id: REQ-56
title: Clarify Design vs Trace responsibilities in loom-developer role including repo-wide reference scan for breaking changes
---
# REQ-56 Clarify Design vs Trace responsibilities in loom-developer role including repo-wide reference scan for breaking changes: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-56 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Clarified Design (architecture, contracts, user-facing/system entrypoints; not an exhaustive file list) vs Trace (./loom trace history lookup + repo-wide reference scan across production code, tests, and config/script/asset files for breaking changes) across modules/dev/agents/developer.md, modules/dev/templates/requirement.md, and modules/dev/skills/loom/SKILL.md
- Added non-blocking jitr inject rule modules/dev/rules/dev.trace-breaking-scan.md triggered on loom write <ID> trace and loom set <ID> traced=yes to remind developers to scan repo-wide references for breaking changes

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-14 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

