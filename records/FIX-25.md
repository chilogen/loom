---
id: FIX-25
title: Completion can accept untracked code that does not land
---
# FIX-25 Completion can accept untracked code that does not land: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-25 -->

## Results <!-- @results -->
- 2026-11-20 Guard against unfixed source: FAIL as expected. completion-refuses-untracked-files: status=done returned success, landed the committed branch tree without untracked-source.txt, deleted the branch, and only then kept the workspace because the untracked file remained.
- 2026-11-20 Approved guard PASS after the fix. Related completion regression set PASS: done-workspace-cleaned, fixed-workspace-cleaned, completion-is-serial, acceptance-refusal-keeps-failure-details, work-record-on-branch, done-one-commit. ./loom check: 70 deliverables, 0 errors, 0 warnings. ./loom sync --check: generated files are up to date.
- 2026-11-20 Acceptance passed (`scenarios/run`, run by the program on landing)

## Changes <!-- @changes -->
- Completion precheck now asks Git to enumerate every untracked file, so it can reject acceptance inputs absent from the committed landing tree while still excluding the current deliverable work record by its exact path. The approved guard moved unchanged from scenarios/todo/ to scenarios/.
