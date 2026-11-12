---
id: REQ-14
title: Push the ledger to the remote so other machines see claims
---
# REQ-14 Push the ledger to the remote so other machines see claims: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve. The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-14 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-12 developer: Known limit: an offline write when there's no local ledger yet creates a ledger with no common ancestor with the remote, and sync stops and tells the human because the first commit has no Loom-Command; likewise, when commits written by the old engine without Loom-Command diverge, it stops without guessing.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- Every ledger commit gained Loom-Command (always present), Loom-Input (the content of write) and Loom-Env (order token, LOOM_ACTOR); without LOOM_ACTOR, actor takes GIT_AUTHOR_NAME first, so replayed titles still name the original person.

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-12 Also verified three things beyond the scenarios with a probe script: an order taken offline keeps its token after sync, and writing with it continues to succeed; content written offline with write (from stdin) is still in the design section after replay; REQ-5 created offline, whose number was already taken on the remote, replays as REQ-6, and the later claim follows to REQ-6 and tells the person.
- 2026-11-12 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
