---
title: md files every session reads in project/ stay in budget; trim or split by reader
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['project/*.md']
deliver:
  as: block
topic: loom.doc-budget
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [project/vision.md], content: "# Game vision\n"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [project/tech-stack.md], content: "## Code conventions\n- Functions no longer than 40 lines"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [design/combat.md], content: "# Combat\n"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [project/extensions/levels/README.md], content: "# Levels module\n"}
---
```python3 jitr-judge
import json, os, sys
BUDGET = {{cfg.md_budget|py}}
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
base = ev.get("root") or ev.get("cwd") or os.getcwd()
for raw in ev.get("paths") or []:
    full = raw if os.path.isabs(raw) else os.path.join(base, raw)
    limit = BUDGET.get(os.path.relpath(full, base).replace(os.sep, "/"))
    if not limit:
        continue
    if ev.get("effect") == "write" and ev.get("content") is not None:
        n = len(ev["content"].splitlines())                  # a whole-file write: look at the content after writing
    elif os.path.isfile(full):
        n = sum(1 for _ in open(full, encoding="utf-8", errors="replace"))
    else:
        continue
    if n > limit:
        sys.exit(0)
sys.exit(1)
```
Every session reads these files, and the line budget is {{cfg.md_budget}} (adjustable via `[module.weave] md_budget` in `loom.toml`). After this operation the file is over budget:
1. Trim first: delete what readers can infer from other content, and outdated content.
2. Still over: split by reader. Content needed only by one role or at one moment (code conventions, asset pipeline, conventions of one system) moves to a new file under `project/`, leaving one line in its place, "<what>: see `project/<file>.md`", so those who need it can follow it.
3. Write the trimmed whole back with Write (editing an over-budget file keeps getting blocked).
