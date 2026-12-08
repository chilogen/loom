---
id: REQ-50
title: ./loom check treats finished deliverables as an archive and skips them
---
# REQ-50 ./loom check treats finished deliverables as an archive and skips them: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-50 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-12-09 developer: Archived = status in kind's terminal list AND file stem already starts with filename_number(priority,status,terminal)-ID (exact or followed by '-', so 5-REQ-1 doesn't match 5-REQ-10). Put the predicate in loomkit/ledger/standing.py next to filename_number so FIX-4's tier and the archive test share one definition.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- loomkit/ledger/standing.py: new archived(doc, terminal). loomkit/commands/check.py: per-deliverable loop skips archived deliverables entirely (they remain in pl.docs, so references resolve); stray pointers, module check hooks, sync/budget checks unchanged. Scenario check-skips-archived-deliverables.py moved from scenarios/todo/ to scenarios/.

## Results <!-- @results -->
<!-- What was verified. Whether acceptance passed is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-12-09 scenarios/run: 141 scenarios, all PASS (incl. check-skips-archived-deliverables, terminal-statuses-sink, trace-section-arrives-on-upgrade). Workspace engine check on the repo ledger: 0 errors, 49 -> 14 warnings; the 35 gone are finished+sunk requirements, the 14 left are missing-Trace warnings on unfinished (wanted, 2-/3-/4-) requirements, kept by design point 3/5.
- 2026-12-09 Acceptance passed (`scenarios/run`, run by the program on landing)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

