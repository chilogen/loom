---
title: Before writing personal memory, ask if it holds for others; if so, commit it
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['**/memory/**', '**/memories/**', '**/MEMORY.md', '**/CLAUDE.local.md']
deliver:
  as: inject
topic: loom-dev.harness-memory
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [/home/dev/.claude/projects/loom/memory/jitr-pwd.md], content: "jitr needs export PWD"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [README.md], content: "Contents"}
---
You're writing personal harness memory, which other developers, other machines and other harnesses can't see. First ask: would this still hold for a different developer, a different machine, a different harness?

If so, it's a fact of this repository and goes into the repository: a lesson useful only at some moment → a rule in `.jitr/units/`; something always needed → `README.md` or `AGENTS.md`; something wanted but not done → a file in `requirements/`. Only personal preferences that don't hold stay in memory.
