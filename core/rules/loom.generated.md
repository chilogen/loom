---
title: Generated files aren't edited by hand; change the source and run ./loom sync
trigger:
  events: [tool]
  tools: [write, edit]
  paths: [AGENTS.md, CLAUDE.md, loom, '.claude/agents/loom-*.md', '.claude/skills/loom/**', '.claude/skills/loom-*/**', '.jitr/loom/**']
deliver:
  as: block
topic: loom.generated
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [AGENTS.md], content: "new rule"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [.claude/agents/loom-implementer.md], content: "x"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/AGENTS.project.md], content: "new rule"}
---
This is output of `./loom sync`; hand edits get overwritten. Project rules go in `project/AGENTS.project.md`; new roles, Skills and rules become `project/extensions/<name>/` modules; then run `./loom sync`.
