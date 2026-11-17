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
`loom init` records the engine source in the new project's loom.lock (when the checkout has no origin remote) as the symlink-resolved path of the engine, because it writes `LOOM_DIR`, which is built from `Path(__file__).resolve()`. REQ-20 (and its approved scenario engine-by-lock.py) expects the lock to name the upstream as it was given. Seen whenever the path init runs through contains a symlink, e.g. TMPDIR=/tmp/bm1000/… → /home/a/.cache/botmux/session-tmp/…, where engine-by-lock.py fails. Human decision: fix the code, not the scenario — init records the path it was invoked through (absolute, symlinks not resolved); LOOM_DIR's other uses stay resolved.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
Proposed, awaiting human approval. On branch `FIX-16-engine-by-lock-fails-when-tmpdir-is-a-sy`:

- init-lock-path-as-given.py: copies the workspace source into a git upstream under `<dir>/real/`, makes `<dir>/link → <dir>/real`, runs `loom init` through `<dir>/link/upstream/loom.py`, and asserts the lock's source is exactly `<dir>/link/upstream` (the path as invoked, not resolved), and that `./loom version` in the new project names that path. The symlink is made inside the scenario, so it reproduces regardless of whether the machine's TMPDIR is a symlink.

Verified through scenarios/run against unfixed source: FAIL (lock records `…/real/upstream`, expected `…/link/upstream`), both with the symlinked TMPDIR and with TMPDIR set to its resolved path. No production code or approved scenario changed.

## Said <!-- @said -->
- 2026-11-17 Fix the code, not the scenario: init records the engine source as the path it was invoked through (absolute, symlinks not resolved). Keep it narrow: don't change LOOM_DIR's other uses; derive the unresolved path only for what's written to the lock. (developer)
