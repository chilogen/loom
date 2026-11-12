---
title: Python files must not exceed 500 lines
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ["**/*.py"]
deliver:
  as: block
topic: python.file-length
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: ["game/generated.py"], content: "line 1\nline 2\n"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: ["tools/legacy.py"], content: "def package():\n    pass\n"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: ["README.md"], content: "# Game\n"}
  - expect: miss
    event: {kind: tool, tool: read, paths: ["game/player.py"]}
---
```python3 jitr-judge
import json
import sys
from pathlib import Path

event = json.load(sys.stdin)
event = event.get("event", event)
paths = event.get("paths") or []

for raw_path in paths:
    path = Path(raw_path)
    if path.suffix != ".py":
        continue

    if event.get("effect") == "write" and event.get("content") is not None:
        line_count = len(event["content"].splitlines())
    elif path.is_file():
        with path.open("r", encoding="utf-8", errors="replace") as source:
            line_count = sum(1 for _ in source)
    else:
        continue

    if line_count > 500:
        sys.exit(0)

sys.exit(1)
```
Python files must not exceed 500 lines. The complete file involved in the current operation already exceeds the limit; first split it into several modules by responsibility, adjusting imports and tests accordingly, then continue editing.
