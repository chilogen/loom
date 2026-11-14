---
id: FIX-2
title: A practice extension depending on a newer core breaks ./loom before the upgrade
status: open
violates: REQ-1
at: design/project.md 'The engine doesn't live in the project': a breakage only affects the product, the tool changes only at a moment humans know about
repro: in the framework repository, declare a loom-dev gate on a kind that only the workspace core has (REQ-24 did), ./loom version → 'gate … references a kind that isn't enabled' for every command including upgrade; expected the locked tool to keep working until ./loom upgrade
owner:
caused_by:
decided_by:
from: []
created: 2026-11-14
updated: 2026-11-14
about: [engine, lock]
priority: high
---

# FIX-2 A practice extension depending on a newer core breaks ./loom before the upgrade

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-2), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
