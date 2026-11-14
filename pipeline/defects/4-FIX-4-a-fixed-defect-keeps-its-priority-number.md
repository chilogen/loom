---
id: FIX-4
title: A fixed defect keeps its priority number in the file name instead of sinking to tier 5
status: fixed
violates: REQ-18
at: design/two-histories.md 'What follows': sorting is decided by the number at the front of the file name
repro: take a defect to status=fixed, ls .ledger/pipeline/defects → still 1-FIX-n-… (or 4-); expected 5-FIX-n-…, as a done requirement is 5-REQ-n-… (filename_number() in loomkit/ledger/standing.py knows only the literal statuses done and dropped, not the kind's terminal statuses)
owner: developer
caused_by: unknown
decided_by:
from: []
created: 2026-11-14
updated: 2026-11-14
about: [ledger, defect]
scenario_by: quantuzo
basis_guard: def81f915335a5db
merged: main@c7c6e482483a
---

# FIX-4 A fixed defect keeps its priority number in the file name instead of sinking to tier 5

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-4), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
A requirement that reaches `done` is renamed to `5-REQ-n-…` and a dropped one to `6-…`, so finished work sinks below the to-dos in the folder. A defect that reaches `fixed` keeps its priority number (`1-FIX-n-…`), so it still sorts among the open ones. `filename_number()` in `loomkit/ledger/standing.py` compares the status with the literal words `done` and `dropped`; a kind whose finished status has another name (`fixed` for defects and snags, `triaged`, `approved`, `cancelled` in the modules) never sinks. `./loom check` uses the same function, so it doesn't notice.

Raised by quantuzo, 2026-11-14: "fix修复完成后，文件没有变为已完成态，还是数字1，应该换为数字5。"

Proposed rule for the fix, in words the engine already has: a kind's `terminal` list says which statuses are finished; the first one listed is "finished" (tier 5), the others are "ended otherwise" (tier 6). That gives `fixed` → 5 and `dropped` → 6 for defects, and keeps `done` → 5, `dropped` → 6 for requirements.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios/todo/terminal-statuses-sink.py: a defect or snag that reaches its first terminal status (fixed) has file name number 5, one that is dropped has 6, a requirement's done and dropped stay 5 and 6, and `./loom check` flags a file whose number doesn't follow (fails before the fix)

