---
title: Before writing personal memory, ask if it holds for teammates; if so, commit it
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['**/memory/**', '**/memories/**', '**/MEMORY.md', '**/CLAUDE.local.md']
deliver:
  as: inject
topic: loom.harness-memory
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [/home/dev/.claude/projects/my-game/memory/build-cmd.md], content: "import resources before building"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [/home/dev/.claude/projects/my-game/memory/MEMORY.md], content: "- [Build command](build-cmd.md)"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/tech-stack.md], content: "import resources before building"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [game/memory_pool.gd], content: "extends Node"}
---
You're writing personal harness memory, which teammates, other machines and other harnesses can't see. First ask: would this still hold for a different teammate, a different machine, a different harness?

If so, it's a project fact and goes into the project, not memory: something wanted but not done, a long-lived decision → a deliverable (`./loom new`; see `./loom -h` for this project's kinds); a standing convention → `project/AGENTS.project.md` (a team convention, needs human confirmation); a lesson useful only at some moment → a jitr rule (`project/extensions/<name>/rules/`, per `./loom guide extend`). Only personal preferences that don't hold stay in memory.
