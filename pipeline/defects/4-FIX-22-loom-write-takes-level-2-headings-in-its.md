---
id: FIX-22
title: ./loom write takes level-2 headings in its text as new sections: writing back a section with the work record that ./loom show prints after it puts the work record's Thoughts/Changes/Results/Left undone into the ledger deliverable, and no command can remove them
status: open
violates: REQ-22
at:
repro: ./loom show REQ-x | sed -n '/^## Scenarios/,/^# Chains/p' | sed '1d;$d' | ./loom write REQ-x scenarios → ./loom show REQ-x has ## Thoughts … ## Left undone inside the ledger document (before # Work record); writing them empty leaves the headings; expected: write refuses text containing a heading of its section's level, or keeps it inside the section
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# FIX-22 ./loom write takes level-2 headings in its text as new sections: writing back a section with the work record that ./loom show prints after it puts the work record's Thoughts/Changes/Results/Left undone into the ledger deliverable, and no command can remove them

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-22), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
`./loom write <ID> <section>` should replace that section with the given text (REQ-22). Instead, a level-2 heading inside the text becomes a section of its own. That happens because every reader (`show`, `write`, entries, gate basis digests) splits the document at any `##` line. The text after such a heading falls outside the section that was written. Rewriting the section later replaces only the part before the stray heading, so the stray heading never goes away, and no command removes it. Seen in REQ-35: its Scenarios section was written back with the work record that `./loom show` prints after it, and its ledger copy now carries `## Thoughts/Changes/Results/Left undone` with their `@` anchors. Those anchors belong only in the work record.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- write-keeps-headings-in-its-section.py: text written into a section, including plain or anchored level-2 headings, stays in that section with no new section appearing, and rewriting the section without them removes them.

