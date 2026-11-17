---
title: Before adding files to the engine or core — new capabilities go into modules
trigger:
  events: [tool]
  tools: [write]
  paths: ['loomkit/**/*.py', 'core/agents/*.md', 'core/skills/**', 'core/templates/*.md', 'core/harnesses/*.py', 'core/tools/*.py']
deliver:
  as: inject
topic: loom-dev.module-first
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [core/agents/sound-designer.md], content: "---\nname: loom-sound-designer\n---"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [modules/audio/agents/sound-designer.md], content: "---\nname: loom-sound-designer\n---"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/asset-pipeline/agents/asset-producer.md], content: "./loom show first"}
---
If this is a new file: core keeps only what holds whatever the practice (the posting rules, snags, defects, adapters, one entry guide), and new capabilities — new roles, new deliverables, new gates, new tools — become `modules/<name>/`. The engine and modules affect a game repository's project files only through `scaffold/` (copied only when the file doesn't exist) or migration scripts, never directly. If it's overwriting an existing file, ignore this.
