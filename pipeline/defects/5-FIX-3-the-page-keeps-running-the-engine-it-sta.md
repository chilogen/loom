---
id: FIX-3
title: The page keeps running the engine it started with after the lock moves
status: fixed
violates: REQ-1
at: design/project.md 'The engine doesn't live in the project': ./loom always runs the version the lock points to
repro: ./loom open, then ./loom upgrade to a version whose core adds a kind the practice uses → the page shows only 'gate … references a kind that isn't enabled'; ps shows its loom.py from the old engine's cache; expected the page to follow the lock (restart or refuse with a hint)
owner: developer
caused_by: unknown
decided_by:
from: []
created: 2026-11-14
updated: 2026-11-14
about: [page, lock]
priority: high
scenario_by: quantuzo
basis_guard: 510e3aa48c81494a
merged: main@68d6a21c569c
---

# FIX-3 The page keeps running the engine it started with after the lock moves

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-3), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
`./loom open` starts a long-running server with the engine of that moment. After the lock moves (`./loom upgrade`), it keeps serving and posting through the old engine, and showed only "gate … references a kind that isn't enabled" once the practice used something the old engine lacked. Fix (chosen by quantuzo, 2026-11-14): don't restart; on each request, if the lock now points to another engine, refuse with a message to run `./loom open` again.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios/todo/page-follows-lock.sh: once the lock moves, the page's reads say to run ./loom open again, and a judgment clicked on it is refused and not posted

