---
id: FIX-8
title: Requirement acceptance refusal can hide the actual failing scenario
---
# FIX-8 Requirement acceptance refusal can hide the actual failing scenario: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show FIX-8 -->

## Thoughts <!-- @thoughts -->
- 2026-11-15 developer: The human directed completion after the minimal fix and regression condition were explained: an early failure followed by more than thirty PASS rows must remain visible. Record that authorization for the concrete guard. Keep the full acceptance command output on failure; the command exit code and completion refusal retain their existing behavior. Git history traces the thirty-line limit to REQ-1 (8d371b9).
- 2026-11-15 developer: The shared checkout switched to REQ-5 during this work. The completion precheck refused the wrong branch. With its workspace clean and tip exactly our FIX-8 commit, preserved that commit on the intended FIX-8 branch and removed only that misplaced commit from REQ-5. Continue in a separate git worktree so subsequent acceptance and landing do not switch the other workspace.

## Changes <!-- @changes -->
- Failed acceptance now reports its complete stdout and stderr instead of just the last thirty lines, preserving early failure details even when many passing rows follow.

## Results <!-- @results -->
- 2026-11-15 The guarding scenario failed before the fix because FAIL early-scenario was missing from the completion refusal, then passed with the fix through scenarios/run. It checks every report line, stderr, and that the requirement stays building without merge or success evidence. The implemented guard is now scenarios/acceptance-refusal-keeps-failure-details.py.
- 2026-11-15 All scenarios pass (`scenarios/run`, run by the program on entering done)
