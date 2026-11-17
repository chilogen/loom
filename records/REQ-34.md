---
id: REQ-34
title: A new game repository starts on dev and game-dev, and the scenarios stand on them
---
# REQ-34 A new game repository starts on dev and game-dev, and the scenarios stand on them: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-34 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-17 developer: Scenario files written from the approved plan. Example contract chosen so every former thread/task scenario has a counterpart: REQ-1 done (defect target, judged), REQ-2 waiting on both cards (replaces thread_in_review), REQ-3 wanted and unclaimed (replaces TASK-4), REQ-4 dropped (tier 6). The runner moves examples/requirements into the ledger. Where weave held the only instance of a behavior (claim that moves, terminal statuses other than done/dropped, merge set by two extensions), the scenario declares its own extension kind instead of leaning on dev. order-complete: dev declares no writable paths, so 'where it may write' is checked as the workspace the order names. run-is-retired: dev has no reviewer; the send-back is a landing refused by verify. replay-preserves-posting-source, history-keeps-posting-sessions, order-source-is-initial, page-offline and page-knows-engine-words-only use no thread or task and stay unchanged; lib.py's thread_in_review becomes unused.
- 2026-11-17 developer: Moved to building at 2026-11-17 before FIX-21 rewrote the Design section; the gate was valid then. The practice check runs before the directory is made: the modules a practice's scaffold enables, plus the practice, must exist and satisfy every requires. game-dev's scaffold leaves [module.core] conventions at core's default: the conventions rule's own example says project/vision.md is not a convention, and adding it failed the rules pack's tests. The top-level help names no practice (practice-swapped forbids game-dev in it once the practice is removed); init -h still names game-dev. The example was generated with real dev commands in a scratch game repository (REQ-1 landed there), so its basis hashes and work record are what the engine writes.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- loom init with no --practice used to give weave + branching + release-assets (threads, tasks, six roles, prototypes/); it now gives core + dev + game-dev: game/, assets/, project/vision.md and a README in terms of requirements, and no work item, gate or role beyond dev's.
- A practice that is unknown, or whose scaffold can't enable a module it (or a module it enables) requires, used to be laid out partially and fail at sync, leaving the directory behind; it is now refused naming the module before anything is created.
- The example project scenarios/run builds moved from modules/weave/examples (7 threads/tasks/builds) to modules/game-dev/examples: four requirements (done, waiting on both judgments, wanted and unclaimed, dropped), REQ-1's work record and its landed file. The 28 approved scenario files moved from scenarios/todo/ into scenarios/ (with the runner); one-task-one-commit and order-then-start were deleted; lib.py's unused thread_in_review was removed. README and core docs name dev/game-dev as the default.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-17 Prepared unapproved scenario package; scenarios/run baseline: 10 pass, 23 expected failures on missing features or old default fixtures. Active approved scenarios unchanged. Syntax and review patch applicability checked; downstream paths beyond missing dependencies remain unverified.
- 2026-11-17 Each scenarios/todo file run alone through scenarios/run on current code (TMPDIR resolved): the 22 that need the new default or example fail at their first step that needs it (REQ-x not found / unknown kind requirement / no practice game-dev / init leaves the refused directory / modules not dev+game-dev); claim-moves-when-declared, extends-only-adds, module-answers-by-code, no-loose-ends, practice-swapped and terminal-statuses-sink pass, as self-sufficient rewrites of behavior that already holds. A diagnostic copy outside the repository with the revised runner, a provisional example made by real dev commands and a stub game-dev scaffold ran every file to its end: all pass (practice-refused's no-directory assertions excepted, not implemented). Logs in the session scratchpad req34-logs/ (diag/ for the copy).
- 2026-11-17 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

