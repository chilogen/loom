---
id: REQ-29
title: Scenarios are Python, run only through scenarios/run, and a failed step names itself
---
# REQ-29 Scenarios are Python, run only through scenarios/run, and a failed step names itself: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-29 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-14 developer: Handoff: design confirmed (quantuzo, by proxy). Next: a human approves the Scenarios section; then status=building. Order: write lib.py + run first (the three todo scenarios guard them), translate the 46 .sh one by one with 'scenarios/run' as the check, delete the .sh, update developer role / loom-dev scenario rule / README / AGENTS. FIX-4 (terminal statuses 5/6, rule approved by quantuzo) and FIX-5 (example files renamed + scenario counts deliverables) come after, on Python scenarios; their guards are scenarios/todo/terminal-statuses-sink.py and example-checks-clean.py and still need human approval of the Guard section. Note: an order can't be taken over for 2 h after activity; writes worked without a token on this branch.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Replaced all 51 shell scenarios, the runner and the helper library with standard-library Python. Commands are checked steps, direct execution refuses, and scenario guidance now documents Python and the runner. All three new REQ-29 acceptance scenarios pass.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-14 All three new acceptance scenarios pass. All 51 migrated scenario headers match their approved originals. Direct execution of all 56 current and todo scenarios refuses with runner guidance; compileall and generated-file checks pass. The first full run exposed five migration issues (stdout/stderr handling and a missing import), now corrected; final full acceptance follows on entering done.
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

