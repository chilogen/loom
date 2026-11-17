---
id: FIX-21
title: ./loom write keeps a section's leading comment and then adds the copy the text already starts with, so writing back a section as ./loom show printed it doubles the comment every time (REQ-34's design comment is now 13 copies)
status: open
violates: REQ-22
at:
repro: loom init a framework project; ./loom new requirement x; ./loom show REQ-1#design | sed 1d | ./loom write REQ-1 design (repeat): the design comment goes 1 -> 2 -> 4 -> 8 in the ledger, and a later plain write never removes the copies. Same path: copying the last section from a full ./loom show takes the generated '# Chains' trailer with it, and write stores it as section text (REQ-34 showed Chains 3 times at ledger c787322).
owner: developer
caused_by:
decided_by:
from: []
created: 2026-11-17
updated: 2026-11-17
---

# FIX-21 ./loom write keeps a section's leading comment and then adds the copy the text already starts with, so writing back a section as ./loom show printed it doubles the comment every time (REQ-34's design comment is now 13 copies)

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-21), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
REQ-22 confirms that a section of free text is written via `./loom write`: the text given becomes the section. `_write` (loomkit/commands/edit.py) instead keeps every comment line at the top of the existing section and puts the given text after them. When the text itself starts with that comment, as it does whenever a section is written back the way `./loom show ID#design` printed it, the stored section gains a copy each round (1 → 2 → 4 → 8), and later writes keep all the copies because they all sit at the top. REQ-34's design now holds 13 copies, REQ-35's 5, REQ-30's 2; REQ-33 reached 6 before a hand fix. The same path stores what `./loom show` generates after the last section: copying the Scenarios section out of a full show takes the `# Chains` trailer with it, so REQ-34 once showed Chains three times.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
write-back-what-show-printed.py: writing back what ./loom show <ID>#<section> printed gives the same section every time, its comment stored once.

