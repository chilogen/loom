---
id: FIX-25
title: Completion can accept untracked code that does not land
status: fixed
violates: REQ-28
at: One acceptance per landing: the full suite runs on exactly the code that is squashed onto main
repro: In a deliverable workspace, create an untracked file required by the configured acceptance command, then run ./loom set <ID> status=done. Acceptance sees the file and passes, but completion builds the landing from the committed branch tree, so main lacks the file; only after marking the deliverable done does cleanup keep the workspace because it is dirty. Expected: completion refuses before acceptance/landing, or otherwise guarantees the accepted tree is exactly the landed tree.
owner: developer
caused_by: REQ-22
decided_by:
from: []
created: 2026-11-20
updated: 2026-11-20
scenario_by: quantuzo
basis_guard: 3f2cd37079e2eb21
merged: main@96d0a5b5eb82
---

# FIX-25 Completion can accept untracked code that does not land

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixing → fixed; dropped. status=fixing is the first step of the fix; where a practice puts a gate on it, it's refused until a human judged. Claiming only records who (owner), while open or fixing.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-25), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
Completion's cleanliness precheck excludes untracked files, so the configured acceptance command can read code that is absent from the committed branch tree. Completion then squashes only that committed tree onto main and marks the deliverable done. The later workspace-retirement check preserves the untracked file, but it runs after the incorrect landing and does not make the accepted and landed trees identical.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- completion-refuses-untracked-files.py: when an untracked file in a deliverable workspace can make acceptance pass but cannot be part of the committed tree, completion refuses before landing, names the file, and leaves the deliverable building with its branch and workspace intact.

