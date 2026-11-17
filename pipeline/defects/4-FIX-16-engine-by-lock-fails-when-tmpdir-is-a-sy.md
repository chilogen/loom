---
id: FIX-16
title: engine-by-lock fails when TMPDIR is a symlink: the lock records the resolved upstream path, the scenario expects the path as given
status: open
violates: REQ-20
at:
repro: TMPDIR=/tmp/link-to-elsewhere scenarios/run engine-by-lock (here TMPDIR=/tmp/bm1000/... → /home/a/.cache/botmux/session-tmp/...): AssertionError expected '/tmp/bm1000/.../0-engine-by-lock.lock/upstream' in lock '/home/a/.cache/.../0-engine-by-lock.lock/upstream v0.1.0 <sha>'. Fails on main e6037d1 too; passes with TMPDIR set to its resolved path.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# FIX-16 engine-by-lock fails when TMPDIR is a symlink: the lock records the resolved upstream path, the scenario expects the path as given

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-16), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
