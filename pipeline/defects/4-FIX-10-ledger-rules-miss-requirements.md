---
id: FIX-10
title: The rules that keep ledger writes on ./loom don't cover the framework repository's requirements, so editing the read-only snapshot is never stopped
status: open
violates: REQ-21
at:
repro: In this repository with the loom rules pack attached, edit .ledger/requirements/<REQ>.md with the edit tool (or sed -i). core/rules/loom.ledger-cli.md, loom.entries-cli.md and loom.ledger-shell.md match only .ledger/pipeline/** and pipeline/**, so nothing is delivered; the edit succeeds, is not posted, and the next export overwrites it. Observed 2026-11-16: the Wanted section of REQ-31 was written into the snapshot and lost.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-16
about: [ledger, rule]
---

# FIX-10 The rules that keep ledger writes on ./loom don't cover the framework repository's requirements, so editing the read-only snapshot is never stopped

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-10), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
