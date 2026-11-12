---
title: The engine has three layers importing downward — ledger, assembly, commands
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['loomkit/ledger/**', 'loomkit/assembly/**']
  content: ['\.\.(assembly|commands)|loomkit\.(assembly|commands)']
deliver:
  as: inject
topic: loom-dev.engine-layers
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/ledger/pipeline.py], content: "from ..commands.order import issue"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/assembly/sync.py], content: "    from ..commands.modules import cmd_enable"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/ledger/pipeline.py], content: "from .orders import close_orders"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/commands/check.py], content: "from ..assembly.sync import sync"}
---
```python3 jitr-judge
import json
import re
import sys

event = json.load(sys.stdin)
event = event.get("event", event)
content = event.get("content") or ""
upper = {"ledger": r"assembly|commands", "assembly": r"commands"}
for path in event.get("paths") or []:
    m = re.search(r"loomkit/(ledger|assembly)/", path)
    if m and re.search(r"(?:\.\.|loomkit\.)(?:%s)\b" % upper[m.group(1)], content):
        sys.exit(0)
sys.exit(1)
```
What you just wrote makes a lower layer import an upper one. `loomkit/` has three layers, importing downward only: `ledger/` imports only itself, `assembly/` imports only `ledger/`, and `commands/` imports both. That way reading a command only needs reading downward. If a lower layer needs a function from an upper one, the function is in the wrong layer: move it down, rather than dodging with a deferred import inside a function.
