---
id: FIX-15
title: An order's worktree gets none of the project's rules: jitr applies a profile by the session's directory, and the worktree that order and enter prepare has no jitr profile of its own
status: open
violates: REQ-1
at:
repro: With the REQ-5 engine (main e6037d1): ./loom order REQ-n --as developer creates ../<project>_worktree/REQ-n; there jitr unit list shows 0 loom/ units (23 in the main checkout) and jitr profile list shows every profile applies=false → expected the rules delivered there as in the main checkout (REQ-1: the framework repository's rules are delivered by jitr), saw none: e.g. a write into the ledger snapshot or a gate field filled by an Agent is not stopped in the workspace the order names.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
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
