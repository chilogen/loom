---
id: REQ-37
title: A defect can't be worked on before its guarding scenario is approved
---
# REQ-37 A defect can't be worked on before its guarding scenario is approved: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-37 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-17 developer: Direction relayed by the launching agent on behalf of quantuzo (not verbatim, so not recorded as said): add a fixing status, guard gate on open → fixing. Found while drafting: gate 'after' today only requires the fields, so open → fixed (and wanted → done) could skip the gated status even after the change; and a stale judgment refuses only its to-status, not its after-status. Hence principles 3 and 6.
- 2026-11-17 developer: Rebased onto main after REQ-36: the revised defect-fixed-guarded.py keeps REQ-36's acceptance evidence text (acceptance didn't pass / Acceptance passed) together with REQ-37's fixing steps. REQ-36's framework-stands-on-dev.py, approved and landed after REQ-37's scenarios were approved, goes open → fixed, which the engine rule now refuses; a revised copy (adds status=fixing, the scenario_by refusal moves to status=fixing) is in scenarios/todo/ and listed in Scenarios, awaiting approval. Done waits on it.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- A defect may now be fixing (declared by core; claims cover open and fixing). Under dev the guard gate sits on open → fixing with fixed after it: status=fixing is refused until a human approved the Guard section, and fixed is reached only from fixing. Engine-wide, a gate's after-status is entered only from its to (or after) statuses and not while that judgment is stale: wanted → done and open → fixed are refused, naming the status to enter first. The dev developer role, the defect template, the extend guide and the generated AGENTS.md / .claude files say so; dev's to-dos list defects being fixed.
- Rebased onto FIX-19: dev's developer role keeps both 'by file name alone' and 'status=fixing is the first step'; generated files reassembled with the workspace engine. framework-stands-on-dev.py, revised and approved again by quantuzo, moved from scenarios/todo/ with # Approved: quantuzo.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-17 Each of the 10 files fails alone today: the 4 revised ones and fixing-needs-approved-guard, guard-change, dropped-from-fixing, core-only fail because fixing isn't a defect status; fixed-only-from-fixing and after-status-only-through-gate fail because open → fixed and wanted → done go through. In a diagnostic copy (scratchpad, fixing declared in core and the guard gate moved, no engine change) 7 pass and the remaining 3 fail only on the engine rule: open → fixed, wanted → done and fixed / done with a stale judgment are still accepted.
- 2026-11-17 Individually through scenarios/run: the 10 approved scenarios pass; of the other 84, 83 pass and framework-stands-on-dev fails at open → fixed (refused: fixed is entered only through fixing); its revised copy in scenarios/todo/ passes. Logs: scratchpad req37-logs/impl/round1..4.
- 2026-11-17 After rebasing onto FIX-19: framework-stands-on-dev, scenarios-listed-by-name, defect-fixed-guarded and defect-fixing-needs-approved-guard pass individually; sync --check with the workspace engine is up to date.
- 2026-11-17 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

