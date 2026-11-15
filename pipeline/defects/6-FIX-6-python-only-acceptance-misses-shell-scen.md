---
id: FIX-6
title: Resuming the older FIX-1 branch reintroduces its shell guarding scenario after REQ-29
status: dropped
violates: REQ-29
at:
repro: On main c7c6e482483a, ./loom order FIX-1 --as developer rebases the older approved guard commits; scenarios/todo/stale-approvals-all-reappear.sh reappears and scenarios/run scenarios-all-python fails. Expected the resumed approved guard to be Python under REQ-29. The FIX-1 implementation migrates this guard without changing its approved behavior.
owner:
caused_by: FIX-1
decided_by: user
from: []
created: 2026-11-14
updated: 2026-11-15
---

# FIX-6 Python-only acceptance misses shell scenarios left in todo

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-6), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->
Taking FIX-1 after the REQ-29 migration resumes its older branch and replays its draft/approval commits. Those commits add the old shell guarding scenario back into scenarios/todo. The approved REQ-29 no-shell scenario correctly catches it; the prior main itself contains no shell scenarios. FIX-1's implementation translates its approved guard one-to-one to Python, addressing this instance. No runner check change is needed.

### Disposition — 2026-11-15

This was migration cleanup when resuming an older task branch, not an independently established product defect. The existing acceptance scenario already detected the issue, and FIX-1 completed the equivalent Python migration without changing the approved behavior (main commit d69ca32d9aac). No separate implementation is needed for FIX-6; registering it as an independent defect was excessive.

Human decision in this conversation: the user said “直接废弃吧” (drop it), then confirmed “继续吧” after being told that the reason and decision would be recorded before setting dropped. Set status=dropped, decided_by=user; “user” identifies the human in this conversation, not an agent judgment. The technical background is retained above so a new AI session can understand both the original report and why it was dropped via ./loom show FIX-6.

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
