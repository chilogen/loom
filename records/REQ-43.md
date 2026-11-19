---
id: REQ-43
title: Project initialization reveals the capabilities a newcomer can use and helps choose them
---
# REQ-43 Project initialization reveals the capabilities a newcomer can use and helps choose them: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-43 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Added practice [init] metadata for relevant and recommended capabilities; game-dev recommends prototype and catalogs prototype, playtest-kit, asset-pipeline, perf-budget and release-assets.
- Initialization now supports catalog-only inspection and repeatable --with/--without overrides, validates metadata, choices and dependencies before creating a directory, prints base/enabled/available capability summaries and setup, and writes the resolved upstream selection to loom.toml.
- Documented the initialization metadata and CLI; moved the three implemented approved scenarios into scenarios/.
- After quantuzo resolved Q-2 and set supersedes=REQ-34, removed the obsolete exact default-module-set constraint from game-starts-on-dev while retaining its core/dev/game-dev and thin-practice checks; adjusted the asset and prototype fixtures only for prototype now being enabled by default.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-20 Prepared three unapproved scenarios in scenarios/todo. Each run alone through scenarios/run and failed at its first missing behavior: default init does not reveal prototype, catalog-only init still requires a directory, and --with/--without are unrecognized. No scenario reached a later unrelated assertion.
- 2026-11-20 All three approved REQ-43 scenarios pass together through scenarios/run. Related init/practice/dev/capability regressions pass: init-with-practice, practice-refused-before-creating, dev-only-project-lands-a-requirement, fresh-game, capabilities-add-no-steps.
- 2026-11-20 Full active acceptance before moving the three new scenarios: 106 pass and 3 fail, all from the approved default-prototype behavior conflicting with older scenario fixtures: game-starts-on-dev exact old module set, assets-and-performance-on-dev exact old module set, and prototype-stays-in-its-requirement expecting enabling prototype to create a commit. Q-2 records the required human supersession decision. python3 loom.py --root . check otherwise reaches only that unanswered Q-2.
- 2026-11-20 After Q-2, the three approved REQ-43 scenarios and the three minimally reconciled older scenarios each pass alone. Full acceptance passes: 112 scenarios in 205.2s.
- 2026-11-20 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

