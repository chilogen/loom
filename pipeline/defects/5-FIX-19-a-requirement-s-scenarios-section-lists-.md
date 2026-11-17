---
id: FIX-19
title: A requirement's Scenarios section lists scenarios/todo/ paths, so moving an implemented scenario either voids the approval or leaves a stale path
status: fixed
violates: REQ-1
at: design/project.md "the framework development practice": the scenarios gate takes the original text as its basis and a judgment holds for the version seen; approved scenarios stay in scenarios/
repro: ./loom show REQ-32 → Scenarios lists scenarios/todo/supersede-when-newer-done.py, which no longer exists (moved to scenarios/ per the wrap-up rule); correcting the path would change the @scenarios basis and void the approval. Expected: the section names scenarios so that moving an implemented one changes nothing a human approved.
owner: developer
caused_by: REQ-1
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: d37cc42ddf6ae73e
merged: main@3d7f7dcf8d68
---

# FIX-19 A requirement's Scenarios section lists scenarios/todo/ paths, so moving an implemented scenario either voids the approval or leaves a stale path

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-19), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
REQ-1 made the Scenarios section the basis of the "Approve scenarios" gate (a judgment holds for the text seen) and kept approved scenarios in `scenarios/`. But the loom-dev template and rules tell Agents to list scenarios as `scenarios/todo/<name>.py` and, once implemented, to move them to `scenarios/`. Following both breaks one of them: correcting the path voids the human's approval; leaving it makes a done requirement point at a file that no longer exists (REQ-32 lists `scenarios/todo/supersede-when-newer-done.py`). The same holds for a defect's Guard section. Decided by quantuzo: the sections list scenarios by file name alone.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- scenarios-listed-by-name.py: a new requirement's Scenarios guidance no longer asks for scenarios/todo/ paths; a section listing a scenario by file name alone is approved, the scenario runs by that name through scenarios/run from scenarios/todo/ and again after moving to scenarios/, and the section and its approval stay unchanged (fails before the fix: the template asks for scenarios/todo/ paths, and scenarios/run cannot find a bare name in scenarios/todo/)

