---
id: FIX-13
title: The shell rule that keeps ledger edits on ./loom covers only pipeline/: sed -i or a redirect into another snapshot directory such as .ledger/requirements/ isn't stopped
status: open
violates: REQ-21
at:
repro: With the loom rules pack attached, run a shell command that writes a snapshot file outside pipeline/, e.g. sed -i 's/a/b/' .ledger/requirements/5-REQ-21-ledger-ref.md or echo x >> .ledger/requirements/5-REQ-21-ledger-ref.md: every pattern of core/rules/loom.ledger-shell.md requires 'pipeline/' after the optional '.ledger/' prefix, so none matches (checked against the unit's regexes 2026-11-16) and nothing is delivered. Expected per REQ-21: ./loom is the only path that writes the ledger and .ledger/ is a read-only snapshot, so a shell write to any snapshot file is stopped, as FIX-10 now does for file tools. Found while fixing FIX-10; in the framework repository deliverables live in .ledger/requirements/, so the shell rule never fires here.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-17
---

# FIX-13 The shell rule that keeps ledger edits on ./loom covers only pipeline/: sed -i or a redirect into another snapshot directory such as .ledger/requirements/ isn't stopped

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-13), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
