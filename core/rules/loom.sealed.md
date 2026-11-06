---
title: In game projects, don't read the framework's .loom/; open a snag for upstream
trigger:
  events: [tool]
  tools: [read, search]
  paths: ['.loom', '.loom/**', '**/.loom', '**/.loom/**']
deliver:
  as: block
topic: loom.sealed
examples:
  - expect: hit
    event: {kind: tool, tool: read, paths: [.loom/core/docs/20-modules.md]}
  - expect: hit
    event: {kind: tool, tool: search, paths: [.loom]}
  - expect: hit
    event: {kind: tool, tool: read, paths: [.worktrees/TASK-0003/.loom/loomkit/pipeline.py]}
  - expect: miss
    event: {kind: tool, tool: read, paths: [project/tech-stack.md]}
  - expect: miss
    event: {kind: tool, tool: read, paths: [.ledger/pipeline/threads/THREAD-0001-dash.md]}
---
{{include:_lib/sealed.md}}
