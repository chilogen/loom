---
id: FIX-14
title: A requirement's worktree outlives it: after dropped the branch is never archived, and after done or fixed the worktree is left behind detached
status: open
violates: REQ-27
at:
repro: With the REQ-5 engine (main e6037d1): ./loom new requirement x; ./loom enter REQ-n (creates ../<project>_worktree/REQ-n); LOOM_GATE_BY=<human> ./loom set REQ-n status=dropped → expected the branch moved to refs/loom/archive/ and gone from git branch (REQ-27 'A dropped requirement's branch is kept out of sight'), saw '! … is checked out in …: not archived' and the branch still listed. Likewise after ./loom set REQ-n status=done the worktree stays at ../<project>_worktree/REQ-n on a detached HEAD.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-17
---

# FIX-14 A requirement's worktree outlives it: after dropped the branch is never archived, and after done or fixed the worktree is left behind detached

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-14), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->

## Said <!-- @said -->
- 2026-11-16 worktree是哪个需求加上的，这是它的设计实现问题 算个bug吧？ (quantuzo)
- 2026-11-16 可以，这是合理的，登记吧 (quantuzo)
