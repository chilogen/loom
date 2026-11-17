---
title: The engine's Python files must not exceed 300 lines
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['loom.py', 'loomkit/**/*.py']
deliver:
  as: block
topic: python.file-length
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [loomkit/ledger/pipeline.py], content: "def parts(self, d):\n    return []\n"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [modules/release-assets/tools/assets.py], content: "def cmd_push():\n    pass\n"}
---
```python3 jitr-judge
import json
import sys
from pathlib import Path

event = json.load(sys.stdin)
event = event.get("event", event)

for raw_path in event.get("paths") or []:
    path = Path(raw_path)
    if event.get("effect") == "write" and event.get("content") is not None:
        line_count = len(event["content"].splitlines())
    elif path.is_file():
        with path.open("r", encoding="utf-8", errors="replace") as source:
            line_count = sum(1 for _ in source)
    else:
        continue
    if line_count > 300:
        sys.exit(0)

sys.exit(1)
```
This engine file exceeds 300 lines. The cost of reading a file is its full length (`design/engine-words.md` "One file, one thing"): first check whether it holds more than one thing, split it by thing into several files each with a name that says what it is, then carry on editing. Python files outside the engine are capped at 500 lines (rule `python.max-500-lines`).
