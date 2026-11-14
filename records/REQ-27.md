---
id: REQ-27
title: A requirement has one branch from the start, and entering it is a loom command
---
# REQ-27 A requirement has one branch from the start, and entering it is a loom command: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-27 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- ./loom enter <ID> [--abort]: goes to the deliverable's own branch (kinds declaring merge; name = ID and slug), creating it from main with uncommitted changes carried along, or rebasing it onto main in a clean workspace; loom drives the whole rebase (re-run stages the resolved files and continues, stops naming files at each conflict), --abort returns to where it was; refuses when the branch is checked out in another worktree; doesn't claim or change status
- taking an order of a kind that owns a branch says next: ./loom enter <ID>
- done merges the deliverable's own branch, whichever branch is checked out; the work record written in this workspace goes onto that branch; the workspace moves to main only if it stood on the landed branch; a branch that no longer lands cleanly is refused with ./loom enter <ID>, no git command
- ending in a terminal status other than the merging one (dropped) moves the branch to refs/loom/archive/<branch> and deletes it
- the loom-dev developer role and AGENTS.base.md say to enter the requirement before writing any repository file for it
- ./loom order enters the deliverable's own branch before claiming (kinds that own a branch; not when replaying a write); a refused enter claims nothing and its refusal says what to do
- the order's next: ./loom enter hint and the enter lines in the developer role and AGENTS.base.md are gone; the /loom entry guide says to enter before writing a requirement's files while refining in conversation
- entering a branch you already stand on that is up to date with main no longer requires a clean workspace
- done is refused unless the workspace is on the deliverable's own branch, saying to run ./loom enter <ID> first; the code that landed from another branch (work record committed onto it, workspace left alone) is removed
- the exception that let entering a branch you already stand on skip the clean-workspace check is withdrawn (not accepted by quantuzo): entering an existing branch, and so taking its order, always needs a clean workspace

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-14 the 5 new scenarios pass; full scenarios/run: 47 pass, 1 fails: done-one-commit (approved earlier, works on a branch named feat/REQ-1-page and expects done to squash it into main)
- 2026-11-14 full scenarios/run: 48 pass
- 2026-11-14 full scenarios/run: 48 pass after done became own-branch-only
- 2026-11-14 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

