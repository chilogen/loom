---
id: FIX-1
title: When both of a requirement's approvals go stale, only Confirm design reappears
status: fixed
violates: REQ-1
at: project/extensions/loom-dev/module.toml [[gates]] scenarios: 'if the scenarios change later, this card shows up again'
repro: confirm the design and approve the scenarios of a requirement, change both sections, ./loom next human → only 'Confirm design' is listed; expected both cards (outdated() in loomkit/ledger/gates.py returns only the first stale gate)
owner: developer
caused_by: REQ-1
decided_by:
from: []
created: 2026-11-14
updated: 2026-11-14
about: [gate]
priority: high
scenario_by: quantuzo
basis_guard: 087011ceb327806a
merged: main@d69ca32d9aac
---

# FIX-1 When both of a requirement's approvals go stale, only Confirm design reappears

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-1), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
When both a requirement's design and its scenarios change after a human approved them, `./loom next human` shows only "Confirm design"; "Approve scenarios" appears only after the design is confirmed again, and `./loom check` warns only about the design. `outdated()` in `loomkit/ledger/gates.py` returns the first stale gate; it was written when a transition had one gate, and REQ-1 added the second without changing it.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios/todo/stale-approvals-all-reappear.sh: both cards reappear at once when design and scenarios both changed, and ./loom check warns about both

