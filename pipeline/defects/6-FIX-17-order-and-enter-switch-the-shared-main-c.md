---
id: FIX-17
title: order and enter switch the shared main checkout's branch: refused or worktree-less calls still check out and rebase the deliverable's branch in the main checkout, under other sessions
status: dropped
violates: REQ-5
at:
repro: In the main checkout (on main, other sessions using it), run ./loom order FIX-13 --as developer for a deliverable whose order is already taken (refused: 'already been taken'), then ./loom enter FIX-13: git reflog of the main checkout shows 'rebase: checkout FIX-13-…', 'checkout: moving from FIX-13-… to main' and no worktree is created; concurrently other agents' calls left the main checkout on FIX-12-… and then FIX-14-…. Expected per REQ-5 (several orders at once): each order works in its own worktree, and a refused order or enter leaves the main checkout's branch and working tree alone. Seen 2026-11-17 02:04.
owner:
caused_by:
decided_by: quantuzo
from: []
created: 2026-11-17
updated: 2026-11-17
---

# FIX-17 order and enter switch the shared main checkout's branch: refused or worktree-less calls still check out and rebase the deliverable's branch in the main checkout, under other sessions

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-17), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
