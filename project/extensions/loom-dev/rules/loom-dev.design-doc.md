---
title: Design docs state only essential principles and why — structure, end state
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['design/*.md']
deliver:
  as: inject
topic: loom-dev.design-doc
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [design/posting.md], content: "# Only what is posted counts\n\nStatus: draft"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [design/weave.md], content: "### Warp checks run at posting time"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [sessions/2026-11-11-engine-readable-in-parts/design.md], content: "# One word, one home\n\nStatus: draft."}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [requirements/1-high-readable-page.md], content: "# The human's page should be comfortable to read"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/weave/docs/00-overview.md], content: "three loops"}
---
Design documents: drafts go in this work's session (`sessions/<date>-<short-name>/design.md`), and once a human confirms, `git mv` into `design/` — `design/` holds only confirmed principles that every later change must follow. After the first line, write the status (draft / confirmed by a human); the body is the principles that decide the essence, each followed by its why; implementation, interfaces, file lists and cases that follow from the principles aren't enumerated. A design should have only one invariant, with the other principles as its consequences; when two principles seem to say separate things, first find the unit they share.

Four things that have always held in Loom, which the new design must be compatible with: facts live in one place only (the ledger plus git; the harness's local data is private and disposable); judgment belongs to humans (commands don't judge for humans, they only give criteria, and hand to a human when they can't tell); what can be computed isn't written; Agents in game repositories don't read `.loom/`, so solutions must land in channels they can see.

Give structure, not mechanism: when a human raises a concern ("it must be upgradable"), the answer is who owns what, where it extends from, and which way collaboration flows, not a mechanism like file hashes. The human's examples are symptoms, not the scope; don't optimize just for the examples; for a string of symptoms, first find their common root cause, and restate the design from it.

Write the complete end state: phasing is an implementation matter, and the design doesn't fall back to "do phase one first".

Resolve conflicts yourself: when two requirements contradict, think until it's self-consistent rather than listing options for a human to pick; only a fundamental conflict that still won't resolve after repeated thought is raised, at the end.

Test: later questions ("does it still hold with another harness?") should be answerable from the principles. If answering needs a new table of cases, the essence hasn't been written yet.

Concept names must be distinctive: say what it is (thread, warp, order, snag), not words like workflow or manager that fit anywhere.

Once the design is confirmed, turn it into scenarios for a human to approve (`scenarios/todo/`, listed in the requirement's "Scenarios" section); for parts without scenarios yet, open a requirement each (`./loom new requirement`).
