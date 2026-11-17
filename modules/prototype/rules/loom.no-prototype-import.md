---
title: Production code doesn't reference prototype directories
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['game/**', 'tools/**']
  content: ['prototypes/']
deliver:
  as: block
topic: loom.prototype-boundary
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [game/combat/dash.gd], content: "const Dash = preload(\"res://prototypes/dash/dash.gd\")"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/combat/dash.gd], content: "const Dash = preload(\"res://game/combat/dash_core.gd\")"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [prototypes/dash/main.js], content: "import './prototypes/x.js'"}
---
Prototype code is disposable, and production code doesn't reference `prototypes/`. What carries over is rewritten into `game/` or `tools/` to production standards, as the requirement's design says.
