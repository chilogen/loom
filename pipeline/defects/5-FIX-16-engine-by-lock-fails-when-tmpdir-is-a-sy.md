---
id: FIX-16
title: engine-by-lock fails when TMPDIR is a symlink: the lock records the resolved upstream path, the scenario expects the path as given
status: fixed
violates: REQ-20
at:
repro: TMPDIR=/tmp/link-to-elsewhere scenarios/run engine-by-lock (here TMPDIR=/tmp/bm1000/... → /home/a/.cache/botmux/session-tmp/...): AssertionError expected '/tmp/bm1000/.../0-engine-by-lock.lock/upstream' in lock '/home/a/.cache/.../0-engine-by-lock.lock/upstream v0.1.0 <sha>'. Fails on main e6037d1 too; passes with TMPDIR set to its resolved path.
owner: developer
caused_by: REQ-1
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: bd4b4293fafc576b
merged: main@350fdab609dd
---

# FIX-16 engine-by-lock fails when TMPDIR is a symlink: the lock records the resolved upstream path, the scenario expects the path as given

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-16), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
`loom init` records the engine source in the new project's loom.lock (when the checkout has no origin remote) as the symlink-resolved path of the engine, because it writes `LOOM_DIR`, which is built from `Path(__file__).resolve()`. REQ-20 (and its approved scenario engine-by-lock.py) expects the lock to name the upstream as it was given. Seen whenever the path init runs through contains a symlink, e.g. TMPDIR=/tmp/bm1000/… → /home/a/.cache/botmux/session-tmp/…, where engine-by-lock.py fails. Human decision: fix the code, not the scenario — init records the path it was invoked through (absolute, symlinks not resolved); LOOM_DIR's other uses stay resolved.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- init-lock-path-as-given.py: loom init run through a symlinked path records the engine source in the lock as the path it was invoked through (not symlink-resolved), and the new project's ./loom version names that path; the symlink is made inside the scenario, so it reproduces regardless of the machine's TMPDIR (fails before the fix: the lock records …/real/upstream)

## Said <!-- @said -->
- 2026-11-17 Fix the code, not the scenario: init records the engine source as the path it was invoked through (absolute, symlinks not resolved). Keep it narrow: don't change LOOM_DIR's other uses; derive the unresolved path only for what's written to the lock. (developer)
