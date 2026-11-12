---
title: One file, one thing in the engine — the file name must say each command it holds
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['loomkit/**/*.py']
deliver:
  as: inject
topic: loom-dev.one-file-one-thing
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [loomkit/commands/upgrade.py], content: "def cmd_upgrade(reg, a):\n    pass\n\n\ndef cmd_version(reg, a):\n    pass\n"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [loomkit/commands/version.py], content: "def cmd_version(reg, a):\n    pass\n"}
---
```python3 jitr-judge
import json
import re
import sys
from pathlib import Path

event = json.load(sys.stdin)
event = event.get("event", event)

for raw_path in event.get("paths") or []:
    path = Path(raw_path)
    if event.get("effect") == "write" and event.get("content") is not None:
        text = event["content"]
    elif path.is_file():
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        continue
    if len(re.findall(r"^def cmd_\w+", text, flags=re.M)) > 1:
        sys.exit(0)

sys.exit(1)
```
This file implements more than one command. Line counts can't measure "how many things": ask whether the file name can say each one inside (`design/engine-words.md` "One file, one thing, and the file name says what it is"). If it can (set, add and resolve in `edit.py` are all "change one deliverable"), carry on; if not (`upgrade.py` holding version and setup), split by thing, one command per file, in `loomkit/commands/`.
