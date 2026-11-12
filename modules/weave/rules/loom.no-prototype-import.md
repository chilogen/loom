---
title: Production code doesn't reference prototype directories
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['game/**', 'tools/**', '.worktrees/*/game/**', '.worktrees/*/tools/**']
  content: ['prototypes/']
deliver:
  as: block
topic: loom.prototype-boundary
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [game/combat/dash.gd], content: "const Dash = preload(\"res://prototypes/THREAD-0001-dash/dash.gd\")"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/combat/dash.gd], content: "const Dash = preload(\"res://game/combat/dash_core.gd\")"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [prototypes/THREAD-0001-dash/main.js], content: "import './prototypes/x.js'"}
---
Prototype code is disposable, and production code doesn't reference `prototypes/`. What may carry over is limited to what's listed under "Prototype content to carry over" in the thread's spec, rewritten into `game/` or `tools/` to production standards.
