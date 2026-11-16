---
id: FIX-13
title: The shell rule that keeps ledger edits on ./loom covers only pipeline/: sed -i or a redirect into another snapshot directory such as .ledger/requirements/ isn't stopped
status: fixed
violates: REQ-21
at:
repro: With the loom rules pack attached, run a shell command that writes a snapshot file outside pipeline/, e.g. sed -i 's/a/b/' .ledger/requirements/5-REQ-21-ledger-ref.md or echo x >> .ledger/requirements/5-REQ-21-ledger-ref.md: every pattern of core/rules/loom.ledger-shell.md requires 'pipeline/' after the optional '.ledger/' prefix, so none matches (checked against the unit's regexes 2026-11-16) and nothing is delivered. Expected per REQ-21: ./loom is the only path that writes the ledger and .ledger/ is a read-only snapshot, so a shell write to any snapshot file is stopped, as FIX-10 now does for file tools. Found while fixing FIX-10; in the framework repository deliverables live in .ledger/requirements/, so the shell rule never fires here.
owner: developer
caused_by: REQ-21
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: 9b168db737ac6f93
merged: main@8c8352539a99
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
Proposed, awaiting human approval. On branch `FIX-13-the-shell-rule-that-keeps-ledger-edits-o`:

- scenarios/todo/snapshot-shell-writes-stopped.py: after framework setup, shell write attempts to relative and absolute requirement snapshot paths, a custom snapshot directory, the snapshot root and the existing pipeline/ layout are blocked and directed to ./loom write. Covers sed/perl in-place edits, redirects, tee, copy/move destinations, removal, touch, truncate and Python writes. Reading or copying out of the snapshot, posting through ./loom and ordinary project edits remain allowed. Only jitr tool events are submitted; destructive commands are never executed.

Verified through scenarios/run scenarios/todo/snapshot-shell-writes-stopped.py against unfixed source: FAIL because multiple write attempts outside pipeline/ are not blocked; the check also exposes tee delivering guidance without blocking. No production code or existing approved scenario was changed.

