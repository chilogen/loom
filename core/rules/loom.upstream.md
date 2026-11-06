---
title: Don't change the upstream framework's .loom/ in game projects
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['.loom/**']
deliver:
  as: block
topic: loom.upstream
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.loom/core/templates/thread.md], content: "## New section"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/extensions/levels/module.toml], content: "name = \"levels\""}
---
`.loom/` belongs to the upstream framework and is replaced wholesale on upgrade. This project's customizations become `project/extensions/<name>/` modules; general improvements are committed to the upstream Loom repository, then brought back with `./loom upgrade`.
