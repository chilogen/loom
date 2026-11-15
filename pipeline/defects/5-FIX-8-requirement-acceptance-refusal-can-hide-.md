---
id: FIX-8
title: Requirement acceptance refusal can hide the actual failing scenario
status: fixed
violates: REQ-29
at:
repro: Run the requirement:done verification hook with an early failing scenario followed by more than thirty PASS lines. project/extensions/loom-dev/tools/verify.py keeps only the last thirty output lines, so loom set REQ-11 status=done reports refusal containing only PASS rows and omits the scenario file, line, command and error. Observed during REQ-11 full acceptance with checkpoint-reads-only failing and the later scenarios passing.
owner: developer
caused_by: REQ-1
decided_by:
from: []
created: 2026-11-15
updated: 2026-11-15
scenario_by: quantuzo
basis_guard: ae827ffe8e70f938
merged: main@dc662a5c39c7
---

# FIX-8 Requirement acceptance refusal can hide the actual failing scenario

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-8), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
The requirement:done / defect:fixed acceptance hook correctly refuses completion on a failing acceptance command, but keeps only the final thirty output lines. An early failure followed by many passing rows loses its scenario name, location, command, exit code and diagnostic text from the refusal. REQ-29 requires the reader of a failure to see the failed step.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- `scenarios/todo/acceptance-refusal-keeps-failure-details.py`: an acceptance command emits an early failure with scenario name, file/line, command, exit code and diagnostic, followed by forty PASS rows and a stderr diagnostic; the public completion refusal retains every report line, and the requirement remains building without merge or success evidence. This is the regression check described in conversation before the human instructed completion of FIX-8; it fails before the fix because the first failure line is missing.

## Said <!-- @said -->
- 2026-11-15 你直接推动FIX8的工单流转和完成FIX8的修复吧 (quantuzo)
