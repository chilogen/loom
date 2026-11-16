---
title: Status, creation and gate fields go through loom; the snapshot isn't edited
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['.ledger/**', '**/.ledger/**', 'pipeline/**']
deliver:
  as: block
topic: loom.ledger
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/pipeline/tasks/TASK-3-dash.md], content: "status: review"}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [.ledger/pipeline/threads/THREAD-9-x.md], content: "---\nid: THREAD-9\nstatus: sketch\n---\n"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/pipeline/threads/THREAD-2-x.md], content: "### Experience goals\nThe player dashes through the bullet curtain at the last moment."}
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [.ledger/requirements/REQ-3-x.md], content: "# REQ-3\n"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [pipeline/threads/THREAD-2-x.md], content: "### Experience goals\nThe player dashes through the bullet curtain at the last moment."}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/player.gd], content: "status: review"}
---
```python3 jitr-judge
import json, os, re, sys
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
if ev.get("tool") == "shell":
    sys.exit(1)                                             # shell writes are loom.ledger-shell's: it blocks them even when their content is unknown
FIELDS = ['convention_by', 'decided_by', 'design_by', 'scenario_by', 'scenarios_by']
base = ev.get("root") or ev.get("cwd") or os.getcwd()
content = ev.get("content") or ""
new = dict(re.findall(r"^(\w+):[ \t]*(.*?)\s*$", content, re.M))
for raw in ev.get("paths") or []:
    p = raw if os.path.isabs(raw) else os.path.join(base, raw)
    if ".ledger" in p.split(os.sep):
        sys.exit(0)                                         # the snapshot is read-only: any file, any part of it
    if not p.endswith(".md") or "pipeline" not in p.split(os.sep):
        continue
    if not os.path.isfile(p):
        sys.exit(0 if "status" in new else 1)              # a deliverable created by hand
    head = open(p, encoding="utf-8").read().split("\n---\n", 1)[0]
    cur = dict(re.findall(r"^(\w+):[ \t]*(.*?)\s*$", head, re.M))
    for k in ["status", *FIELDS]:
        if new.get(k) and new[k] != cur.get(k):
            sys.exit(0)                                     # changed the status, or filled in a human gate field on someone's behalf
sys.exit(1)
```
Deliverable status transitions, creation and human gate fields (approved_by, triaged_by, decided_by) go through commands: `./loom set <ID> status=…`, `./loom new <kind> "<title>"`, which check entry conditions and run hooks. With a ledger, `.ledger/` is a read-only snapshot: editing it directly isn't posted, and the next `./loom` overwrites it; write the body with `./loom write <ID> <section>` (content from stdin, replacing the whole section). Without a ledger (deliverables in the workspace's `pipeline/`), the body can be edited directly, leaving these frontmatter items as they are.
