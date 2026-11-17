---
id: FIX-22
title: ./loom write takes level-2 headings in its text as new sections: writing back a section with the work record that ./loom show prints after it puts the work record's Thoughts/Changes/Results/Left undone into the ledger deliverable, and no command can remove them
status: fixed
violates: REQ-22
at:
repro: ./loom show REQ-x | sed -n '/^## Scenarios/,/^# Chains/p' | sed '1d;$d' | ./loom write REQ-x scenarios → ./loom show REQ-x has ## Thoughts … ## Left undone inside the ledger document (before # Work record); writing them empty leaves the headings; expected: write refuses text containing a heading of its section's level, or keeps it inside the section
owner: developer
caused_by: REQ-21
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: 3ca8ca861c474998
merged: main@7a8eff3efc67
---

# FIX-22 ./loom write takes level-2 headings in its text as new sections: writing back a section with the work record that ./loom show prints after it puts the work record's Thoughts/Changes/Results/Left undone into the ledger deliverable, and no command can remove them

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-22), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
`./loom write <ID> <section>` should replace the named section with the given text (REQ-22). Instead, every reader (`show`, `write`, entries, gate basis digests) splits a deliverable at any `##` line. So a level-2 heading in the written text becomes a section of its own, and the text after it falls outside the section that was written. A later rewrite stops at that heading and can't remove it. Writing anchored headings creates sections the deliverable doesn't own. REQ-35 shows this: its Scenarios section was written back together with the work record that `./loom show` prints after it. Its ledger copy now carries `## Thoughts/Changes/Results/Left undone` with the work record's `@` anchors. Expected: the text stays entirely in the named section, with plain headings as body text. Text carrying any section anchor (engine syntax) is refused. A section whose anchor the deliverable doesn't own, such as one left by a retired module, stays where it is untouched: it isn't read, listed or written, and rewriting the section before it never touches it.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
- write-keeps-headings-in-its-section.py: a plain level-2 heading written into a section stays there and is removed by rewriting the section; text carrying a section anchor is refused, naming it, with nothing written; a section whose anchor the deliverable no longer owns is not shown with the section before it, not listed, not writable, and is left byte-for-byte intact when that section is rewritten.

