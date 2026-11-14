---
id: FIX-5
title: The bundled weave example's ledger files lack the number prefix, and fresh-game passes while checking nothing
status: open
violates: REQ-18
at: design/two-histories.md 'What follows': sorting is decided by the number at the front of the file name
repro: ./loom check in the example project scenarios/run builds ($EXAMPLE) → 7 errors 'file name should start with 5-THREAD-1' …; expected clean. scenarios/fresh-game.sh doesn't see it: it checks modules/weave/examples directly, which has no loom.toml, so check reports '0 deliverables, 0 errors'
owner:
caused_by:
decided_by:
from: []
created: 2026-11-14
updated: 2026-11-14
about: [ledger, scenario]
---

# FIX-5 The bundled weave example's ledger files lack the number prefix, and fresh-game passes while checking nothing

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-5), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
