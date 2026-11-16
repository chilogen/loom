---
id: FIX-12
title: The design-doc rule still tells Agents to draft designs in the retired sessions/ directory
status: fixed
violates: REQ-1
at:
repro: Read project/extensions/loom-dev/rules/loom-dev.design-doc.md (delivered as loom/loom-dev.design-doc on writes to design/*.md): its first paragraph says drafts go in sessions/<date>-<short-name>/design.md and are git mv'd into design/ once confirmed. REQ-1 retired sessions/ (plan step 5; scenario framework-own-engine asserts the directory doesn't exist), and the developer role says the design goes into the requirement's Design section or a file in design/. Expected: the rule names where designs live now. Found while fixing FIX-11, 2026-11-16.
owner: developer
caused_by: REQ-1
decided_by:
from: []
created: 2026-11-16
updated: 2026-11-17
scenario_by: quantuzo
basis_guard: 05b8389675c81926
merged: main@60b4aee48be2
---

# FIX-12 The design-doc rule still tells Agents to draft designs in the retired sessions/ directory

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-12), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->
Proposed, awaiting human approval. On branch `FIX-12-the-design-doc-rule-still-tells-agents-t`:

- scenarios/todo/design-guidance-current-location.py: after setup in a framework repository, writing a draft design triggers the jitr design rule; the delivered guidance names the requirement and design/ and does not direct drafts through the retired sessions/ directory.

Verified through scenarios/run scenarios/todo/design-guidance-current-location.py against the unfixed workspace source: FAIL because the delivered rule still says drafts go in sessions/<date>-<short-name>/design.md. No production code or existing approved scenario was changed.

