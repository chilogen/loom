---
title: Every name in the engine shows where it comes from — no import *
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['loom.py', 'loomkit/**/*.py']
  content: ['import\s+\*']
deliver:
  as: inject
topic: loom-dev.named-imports
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "from .base import *  # noqa: F401,F403"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [loom.py], content: "from loomkit.pipeline import *\n"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "from .base import die, git"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/release-assets/tools/assets.py], content: "from gitops import *"}
---
What was just written into the engine uses `import *`. Every name a file in the engine uses must show where it comes from within that file (`design/engine-words.md` "A name points to its home"): change it to `from .<file> import <name>, …`, importing only what's used. Names meant for module code go into the list at the top of `loom.py`, not leaked out through wholesale imports.
