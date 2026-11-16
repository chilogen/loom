---
id: REQ-28
title: Code is accepted once, when it lands, and acceptance reaches nothing outside the machine
---
# REQ-28 Code is accepted once, when it lands, and acceptance reaches nothing outside the machine: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-28 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-17 developer: first landing attempt: 72/73 pass, engine-by-lock fails only because this session's TMPDIR is a symlink (same failure on main e6037d1); posted FIX-16 and land with TMPDIR set to its resolved path, scenarios unchanged

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- scenarios/run removes TYPESAFE_API_KEY and OPENAI_API_KEY from the scenarios' environment, prints each scenario's seconds on its PASS/FAIL line and ends with the run's total
- loom-dev's release hook no longer runs the suite: tools/landed.py refuses to cut a version on a commit without the landing pointer (Loom-Id), saying to land the change as a requirement or a defect; upgrade runs this cheap check before the generated-files check
- practice text: AGENTS.base.md drops 'fixing a small problem doesn't need a requirement' (a small problem is a defect, main changes only by landing) and says upgrade cuts on the landed commit; wrap-up rule, design/two-histories.md and design/project.md say the same; generated files synced
- upgrade-after-landing.py and acceptance-self-contained.py moved from scenarios/todo/ to scenarios/

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-17 by name: upgrade-after-landing, acceptance-self-contained, lock-latest-version, framework-own-engine, page-follows-lock all PASS (12.8s), with TYPESAFE_API_KEY set in the shell
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

