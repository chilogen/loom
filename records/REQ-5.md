---
id: REQ-5
title: Several orders running at once
---
# REQ-5 Several orders running at once: work record

<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve.The deliverable itself (status, judgments, basis) is in the ledger: ./loom show REQ-5 -->

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->
- 2026-11-16 developer: The four scenario scripts approved on 2026-11-15 were never committed and are gone from disk; rewritten from the approved Scenarios section, helpers inlined instead of a req5_support module (scenarios/run would have run it as a scenario).
- 2026-11-16 developer: Completion order is accept, land, then post the status: a failed landing leaves the requirement unfinished rather than done without code. The landing session is added to Loom-Session itself, since its status posting now comes after the commit on main.
- 2026-11-16 developer: Acceptance hooks of a merging status run outside the ledger transaction (transition split into propose / hooks / enter); a hook there that writes the ledger must go through a ledger write, as verify.py's work-record entry already does not need to.

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->
- loomkit/ledger/workspace.py: locate-or-create worktree (default ../<project>_worktree/<ID>/), workspace:ready in the target, completion file lock
- order returns workspace and branch; enter works in the located workspace and never switches the caller; --abort only restores a conflicted rebase
- set status=<merge.at>: completion lock, branch must contain latest main, acceptance outside the ledger lock, source-unchanged check, land, then register
- loom run, LOOM_RUN and [run]/roles.run launch settings removed; design/posting.md, scaffolds, weave docs and skills revised; generated adapters synced
- scenarios: 4 new, 5 replaced (3 enter, 2 run), 2 with the final run call changed, 8 with fixture locations moved into the workspace
- three REQ-32 scenarios landed after the inventory (supersede-by-human-of-done, supersede-when-newer-done, trace-lists-what-landed): fixture work moved into the returned workspace, assertions unchanged

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->
- 2026-11-16 Full scenarios/run on the workspace: 67 of 71 passed first; the 3 fixture-location failures fixed and passing; engine-by-lock fails only when TMPDIR is a symlink (this session's), passes with TMPDIR resolved
- 2026-11-16 All scenarios pass (`scenarios/run`, run by the program on entering done)

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->

