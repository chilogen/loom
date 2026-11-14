---
id: REQ-24
title: A defect found during work has its own deliverable
---
# REQ-24 A defect found during work has its own deliverable: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-24 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-13 developer: Handover: PART 1 (engine + core) done and committed on feat/REQ-24-defect; defect-points-at-a-judgment, defect-any-practice and defect-dropped-by-human pass and moved out of todo, and scenarios/run passes in full; note the engine now also refuses human_fields without LOOM_GATE_BY (needed by defect-dropped-by-human) and --set is repeatable; PART 2 (loom-dev integration, texts, defect-posted-in-one-command and defect-fixed-guarded, done) is next

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Creating a deliverable is entering its first status: fields the kind requires for the template's status must come with --set, and the new:<kind> hook sees the --set fields (LOOM_SETS); a refused creation writes nothing and uses no number
- --set can be given more than once (--set a=1 --set b=2); before, only the last one counted
- An entry declared on a kind whose template has no block for its anchor brings its own '## <label> <!-- @<anchor> -->' section, appended to the deliverable or work record the first time it's written
- Fields in human_fields are refused without a human (LOOM_GATE_BY or by hand), before anything is saved; the refusal says how
- core declares defects (FIX): open → fixed, dropped; open needs violates and repro, fixed needs caused_by and a Guard section, dropped needs decided_by (now a core human field); violates must be a deliverable with a filled gate and no stale approval, otherwise 'it isn't a defect'; caused_by is an existing ID or unknown
- loom.py exposes the gate helpers filled and outdated to module code
- loom-dev extends core defects with a human approval gate over the Guard section, full-suite verification on fixed, defect work-record entries, an unclaimed developer inbox item, reconciliation guidance, and developer-facing instructions; transition prerequisites now stop before later hooks once an earlier condition refuses

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-14 scenarios/run: all 43 scenarios pass, including defect-posted-in-one-command and defect-fixed-guarded; workspace-engine sync --check is current and loom check reports 0 errors and 0 warnings
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

