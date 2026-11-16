---
id: FIX-15
title: An order's worktree gets none of the project's rules: jitr applies a profile by the session's directory, and the worktree that order and enter prepare has no jitr profile of its own
status: fixed
violates: REQ-1
at:
repro: With the REQ-5 engine (main e6037d1): ./loom order REQ-n --as developer creates ../<project>_worktree/REQ-n; there jitr unit list shows 0 loom/ units (23 in the main checkout) and jitr profile list shows every profile applies=false → expected the rules delivered there as in the main checkout (REQ-1: the framework repository's rules are delivered by jitr), saw none: e.g. a write into the ledger snapshot or a gate field filled by an Agent is not stopped in the workspace the order names.
owner: developer
caused_by: REQ-5
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: b01b857c61058a4f
merged: main@9ef31a261876
---

# FIX-15 An order's worktree gets none of the project's rules: jitr applies a profile by the session's directory, and the worktree that order and enter prepare has no jitr profile of its own

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-15), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios/todo/workspace-rules-delivered.py: the workspace that taking an order or entering prepares carries the project's rules — there, as in the main checkout, an Agent filling a requirement's design gate field without a human's go-ahead is stopped by jitr; asking for the same workspace again (enter, takeover) doesn't register it twice.

Verified through scenarios/run against unfixed source: FAIL at "the workspace an order prepares carries no rules" (the main checkout stops it, the order's workspace doesn't). With the fix it passes, as do order-workspace, enter-workspace-recovery and framework-rules-delivered.

Fix (on this branch, not landed): after preparing a workspace, order and enter attach the rules pack there with the same step the setup command uses (register the workspace's jitr profile, add or refresh the pack) — only when the main checkout has a jitr profile, so a project not using jitr on this machine is untouched.

Paired with FIX-14: a registration made here must be removed when Loom removes the workspace, or a dangling path breaks the jitr profile listing for every project (seen 2026-11-17). FIX-14 is the one that removes workspaces; whichever of the two lands second wires the unregistration into that removal.

