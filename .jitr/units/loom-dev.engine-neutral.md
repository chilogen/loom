---
title: The engine and core don't know specific game engines
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['loom.py', 'loomkit/**', 'core/**']
  content: ['(?i)godot|gdscript|\.tscn|\.gd\b|unity|unreal|\.uproject|\.uasset']
deliver:
  as: inject
topic: loom-dev.engine-neutral
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "if path.suffix == '.tscn':"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [core/agents/implementer.md], content: "Run tests in Godot's headless mode"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "def run(root): return 0"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/perf-budget/tools/check_budget.py], content: "godot --headless"}
---
What was just written into the engine or core mentions a specific game engine. The framework is game-engine-agnostic: engine-related things become a module's `[config]`, filled in by the project; core only says things like "the project's build / run / test commands". Mentions purely as illustration may stay, but must be written as examples.
