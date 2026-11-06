---
title: Use concept names in Markdown, not letter-plus-number codes
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['**/*.md']
deliver:
  as: inject
topic: loom-dev.concept-names
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [design/combat.md], content: "## Flow\nL1 validates gameplay, then moves to L2."}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [project/vision.md], content: "The creative director passes G1, G2 and G3."}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [.loom/ROADMAP.md], content: "- **A1 End-of-session reconciliation**: write back into deliverables at session wrap-up."}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/pipeline/threads/THREAD-0001-dash.md], content: "1. Do the generic copy first (C1, C3)"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [design/combat.md], content: "The creative validation loop validates gameplay; the production loop implements approved specs."}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [design/pipeline.md], content: "Write the Spec after the Prototype passes, then split it into Tasks."}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [project/tech-stack.md], content: "Run `./loom show TASK-1234`, covering AC-2 and FB-3, with audio in `MP3`."}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/player.gd], content: "const MAX_SPEED = 300"}
---
```python3 jitr-judge
import json
import re
import sys

event = json.load(sys.stdin)
event = event.get("event", event)
content = event.get("content") or ""

for raw_line in content.splitlines():
    # Literals in backticks don't count; hyphenated deliverable IDs and path fragments are excluded by the boundaries.
    line = re.sub(r"`[^`]*`", "", raw_line)
    if re.search(r"(?<![\w./-])[A-Za-z]{1,3}\d{1,3}(?![\w/-])", line):
        sys.exit(0)

sys.exit(1)
```
What you just wrote contains letter-plus-number codes (such as `A1`, `L2`, `G3`). Such codes only mean something in the conversation that named them; read in another session or by another person, they lose their meaning. **Go back to this file now**, replace every code with a concept name a reader understands at a glance, then carry on with other work.

These forms are violations too, not exceptions: entry IDs (`**A1 End-of-session reconciliation**`, even followed by a name), cross-references ("see B3"), IDs in parentheses ("(C1, C3)"), section letters (`## A.`).

Exempt: deliverable IDs and entry IDs (`TASK-0001`, `AC-2`, `FB-3`), commands, paths, source identifiers, and technical terms in backticks (`MP3`, `UTF8`).
