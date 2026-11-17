---
id: FIX-20
title: loom init writes the engine source into loom.lock as the symlink-resolved path, so engine-by-lock fails whenever the scenarios' temporary directory sits behind a symlink
status: dropped
violates: REQ-29
at:
repro: With TMPDIR a symlink (here /tmp/bm1000/… → /home/a/.cache/botmux/session-tmp/…), scenarios/run scenarios/engine-by-lock.py on unchanged main (fc885ee) fails at line 25: loom.lock holds /home/a/.cache/…/upstream while the scenario expects the LOOM path it passed (/tmp/bm1000/…/upstream). LOOM_DIR is Path(__file__).resolve() in loomkit/ledger/base.py. With TMPDIR resolved it passes.
owner:
caused_by:
decided_by: quantuzo
from: []
created: 2026-11-17
updated: 2026-11-17
---

# FIX-20 loom init writes the engine source into loom.lock as the symlink-resolved path, so engine-by-lock fails whenever the scenarios' temporary directory sits behind a symlink

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-20), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->

## Said <!-- @said -->
- 2026-11-17 Duplicate of FIX-16 (same TMPDIR-symlink failure of engine-by-lock); FIX-20's repro detail (LOOM_DIR resolved in loomkit/ledger/base.py) belongs there.
