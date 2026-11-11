---
title: Design docs state only essential principles and why; roadmap after confirmation
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['design/*.md', 'ROADMAP.md']
deliver:
  as: inject
topic: loom-dev.design-doc
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [design/posting.md], content: "# Only what is posted counts\n\nStatus: draft"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [ROADMAP.md], content: "- Posting: design/posting.md, scenario scenarios/gate-by-hand.sh"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [core/docs/00-overview.md], content: "three loops"}
---
Design documents (`design/`): after the first line, write the status (draft / confirmed by a human); the body is the principles that decide the essence, each followed by its why; implementation, interfaces, file lists and cases that follow from the principles aren't enumerated. A design should have only one invariant, with the other principles as its consequences; when two principles seem to say separate things, first find the unit they share.

Four things that have always held in Loom, which the new design must be compatible with: facts live in one place only (the ledger plus git; the harness's local data is private and disposable); judgment belongs to humans (commands don't judge for humans, they only give criteria, and hand to a human when they can't tell); what can be computed isn't written; Agents in game repositories don't read `.loom/`, so solutions must land in channels they can see.

Roadmap (`ROADMAP.md`): only designs humans confirmed go into "To implement". One line per item, recording only pointers: which section of which design, and the matching scenario file (`scenarios/*.sh`, approved by humans). For items without scenarios, first write scenarios for a human to approve, then implement.
