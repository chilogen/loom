---
id: {{id}}
title: {{title}}
status: open
violates:
at:
repro:
owner:
caused_by:
decided_by:
from: {{from}}
created: {{date}}
updated: {{date}}
---

# {{id}} {{title}}

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixing → fixed; dropped. status=fixing is the first step of the fix; where a practice puts a gate on it, it's refused until a human judged. Claiming only records who (owner), while open or fixing.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from {{id}}), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
