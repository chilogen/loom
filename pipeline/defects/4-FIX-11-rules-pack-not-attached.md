---
id: FIX-11
title: The framework repository's rules pack can't be attached to jitr: four generated units' examples contradict their own triggers, so none of Loom's rules are delivered here
status: open
violates: REQ-1
at:
repro: In this repository (or a fresh clone) with jitr e1a57a8 installed, run ./loom setup: it prints 'jitr pack add failed' naming loom-dev.design-doc, loom-dev.from-scratch, loom.conventions and loom.gate-human; jitr pack list shows only the builtin core pack and the committed .jitr/profile.yaml lists only core. Failing examples: design-doc expects a hit on sessions/…/design.md (trigger: design/*.md); from-scratch on migrations/0004-rename.py (trigger: loom.py, loomkit/**, core/**, modules/**); conventions on project/tech-stack.md (trigger: project/AGENTS.project.md, project/extensions/*/rules/**); gate-human on 'loom set … approved_by=director' (approved_by is not a gate field of this practice). Expected per REQ-1: the rules moved into the practice's rules/ are delivered by jitr after ./loom setup. Observed 2026-11-16.
owner: developer
caused_by:
decided_by:
from: [REQ-13]
created: 2026-11-16
updated: 2026-11-16
about: [rule]
---

# FIX-11 The framework repository's rules pack can't be attached to jitr: four generated units' examples contradict their own triggers, so none of Loom's rules are delivered here

<!-- Defect = the product doesn't do what a human already judged it should.
     open → fixed; dropped. Claiming only records who (owner), while open.
     violates: the deliverable whose human judgment this breaks (at least one of its gates passed, none gone stale); at: the exact clause, optional.
     repro: command → what is seen, what was expected. caused_by: filled by the fixer — the deliverable that caused it, or unknown.
     decided_by: only a human drops a defect. If what was judged turns out unclear, it isn't a defect: derive a want from it (--from FIX-11), and a human drops this. -->

## What's wrong <!-- @wrong -->
<!-- What is seen against what was judged, in a few sentences, understandable without the conversation it was found in. -->

## Guard <!-- @guard -->
<!-- What keeps it from coming back; the practice says what that is. Needed before fixed. -->

## Said <!-- @said -->
- 2026-11-16 好的，改成FIX，REQ13我同意drop，你帮我执行吧 (quantuzo)
