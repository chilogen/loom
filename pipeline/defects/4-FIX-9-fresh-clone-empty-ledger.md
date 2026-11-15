---
id: FIX-9
title: With push = false a fresh clone silently creates an empty ledger instead of fetching the remote's, and ledger sync reports success
status: open
violates: REQ-21
at:
repro: In a repository whose loom.toml has [ledger] push = false and whose remote has refs/loom/ledger: git clone it, run ./loom setup (or any ./loom command). loomkit/ledger/branch.py ensure() skips the fetch because _online() is false, creates an 'init ledger' commit; ./loom next prints 'No to-dos', ./loom ledger sync prints 'Ledger synced' with nothing synced, ./loom check reports every Loom-Ledger pointer on main as outside the ledger. Observed 2026-11-16 on fresh clones of this repository with engine v0.0.8.
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-16
about: [ledger, clone]
---

# FIX-9 With push = false a fresh clone silently creates an empty ledger instead of fetching the remote's, and ledger sync reports success

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-9), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
