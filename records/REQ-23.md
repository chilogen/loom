---
id: REQ-23
title: Refining a requirement doesn't start it: claiming says who, not where
---
# REQ-23 Refining a requirement doesn't start it: claiming says who, not where: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-23 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-13 developer: Scenarios drafted. requirement-to-done.sh gets a revised copy in scenarios/todo/ (the REQ-18 precedent); the current one keeps passing until building replaces it. claim-moves-when-declared passes already on the current engine: it guards weave against the change. Note: claiming REQ-23 itself moved it to design under the current engine; it must reach building before module.toml drops the design status.
- 2026-11-13 developer: claim-says-who.sh as approved used ./loom order --as other, but other isn't a role in the framework repository, so those refusals passed for the wrong reason and the takeover failed. Changed the three lines to ./loom claim --as other (as requirement-to-done.sh already does); the behavior asserted is unchanged. Needs the human's agreement before done.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Claiming a requirement used to move it wanted → design; now claim = { from = [wanted, building] } with no to, so claiming (./loom claim, ./loom order) only sets the owner, in wanted or building, and a takeover in building changes only the owner. The engine's claim declaration accepts from as a list and to as optional; kinds that declare to (weave task: todo → doing) behave as before.
- The design status is gone: requirement statuses are wanted, building, done, dropped; both gates guard wanted → building and can be passed with or without an owner. The to-do "Wanted, nobody on it" lists only requirements with no owner (new inbox option unclaimed = true); the "In design" list is removed. design/project.md, README, the requirement template, the developer role and the extend guide say the same.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-13 scenarios/run passes in full (all scenarios including the four new or revised ones) on the workspace source.
- 2026-11-13 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

