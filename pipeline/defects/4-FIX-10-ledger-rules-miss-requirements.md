---
id: FIX-10
title: An AI's file tools can rewrite the read-only ledger snapshot unstopped: the rules stop only status and gate-field changes
status: open
violates: REQ-21
at:
repro: In a project with a ledger and the loom rules pack attached, use the edit or write tool on the body of a deliverable under .ledger/ (e.g. a section of .ledger/pipeline/threads/THREAD-1-*.md, or in this repository .ledger/requirements/<REQ>.md). The snapshot files are r--r--r-- but their directories are writable, and these tools replace the file by rename, so the write succeeds; core/rules/loom.ledger-cli.md and loom.entries-cli.md fire only for status, gate-field and entry changes under .ledger/pipeline/**, so nothing is delivered. The edit is not posted and the next export overwrites it. Observed 2026-11-16: the Wanted section of REQ-31 was written into the snapshot with the Edit tool and lost.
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
