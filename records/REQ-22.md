---
id: REQ-22
title: The two histories point at each other: the work record travels with the branch, and when done it is squashed into one commit on main that points back to the ledger
---
# REQ-22 The two histories point at each other: the work record travels with the branch, and when done it is squashed into one commit on main that points back to the ledger: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve. The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-22 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-12 developer: 2026-11-12 when REQ-21 was done: once the snapshot is read-only, the old scenarios that edit .ledger/ directly must fail, so the new versions of practice-swapped and requirement-to-done (which need only ./loom write, already implemented in REQ-21) moved from scenarios/todo/ into scenarios/; one-task-one-commit only took in the part "approach and evidence written via ./loom add in the task workspace", and the new version (with checks for the Loom-Id and Loom-Ledger pointers) is still in scenarios/todo/ waiting for this requirement.
- 2026-11-12 developer: The work record lives in records/<ID>.md in the executor's workspace (changeable via setting work_records): one file per deliverable, containing only the work-record sections of the template; entries are declared in [[entries]] with record = "work", and the engine doesn't know entry names. Projects without a ledger keep writing into the deliverable itself.
- 2026-11-12 developer: When reading a work record, if this workspace has none, look on the deliverable's own branch (meta branch): in a worktree that has it checked out, or what's committed on the branch — whoever sets a task to review on main needs to see the approach and evidence on the task branch (for the required_sections entry condition to pass). Writing only goes to the executor's workspace; ./loom add run on main writes into main's workspace, without refusal (listed as not verified in the design).
- 2026-11-12 developer: Merging is declared by the practice: merge = { at = "done", into = "main" } on the kind; the pointers (Loom-Id, Loom-Ledger, Loom-Session) come from pointers() in the engine's ledger/merge.py, which branching's ./loom finish also uses. Order: pass the preconditions first (no uncommitted changes on the branch, merge-tree merges cleanly), post the status, push the ledger somewhere everyone can fetch it, then generate the commit on main from that ledger commit, and finally the ledger records merged (the merge event). Merging in the done hook was considered and dropped: the hook runs before the status is posted, so the pointer couldn't point to the ledger commit recording done.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- ./loom add / resolve / new --from, when writing entries with record = "work", write them into records/<ID>.md in the executor's workspace, not the ledger; ./loom show prints the work record on this workspace (branch) after the deliverable; unresolved entries, required sections and {{from.<entry>}} all count the work record. loom-dev's thoughts, changes, results and left undone, and weave's approach and evidence, are declared as work records.
- When a requirement enters done (loom-dev declares merge), the executor's branch together with its work record is squashed into one [REQ-x] commit on main, carrying Loom-Id, Loom-Ledger, Loom-Session; the branch is deleted, the worktree switches back to main, and the ledger records merged=main@<commit> (Loom-Event: merge). Commits merging tasks into a thread and threads into main carry the same set of pointers. ./loom check verifies every Loom-Ledger on main is in the ledger's history, erroring with that commit if not.
- The two greps in scenario work-record-on-branch gained --exclude-dir=scenarios: the copy of the framework repository carries the scenario files themselves, which contain the words "render with marked", so as written no implementation could pass (minimal fix, needs human confirmation).

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-12 scenarios/run: all 27 pass; work-record-on-branch, done-one-commit and the new one-task-one-commit moved from scenarios/todo/ into scenarios/.
- 2026-11-12 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
