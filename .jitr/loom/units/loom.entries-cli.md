---
title: Append numbered entries with ./loom add and set destinations with resolve
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['.ledger/pipeline/**', '**/.ledger/pipeline/**', 'pipeline/**']
deliver:
  as: block
topic: loom.ledger
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/pipeline/builds/BUILD-0003-v0-3-0.md], content: "- FB-4 [major] Cooldown isn't visible | suggestion: to-fix — FR-1"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/pipeline/threads/THREAD-0002-x.md], content: "- [ ] **Cue type** (from TASK-0004, implementer-1): flash or sound?"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/pipeline/threads/THREAD-0002-x.md], content: "### Experience goals\nThe player dashes through the bullet curtain at the last moment."}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/feedback.gd], content: "- FB-4 [major] x"}
---
```python3 jitr-judge
import json, os, re, sys
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
base = ev.get("root") or ev.get("cwd") or os.getcwd()
content = ev.get("content") or ""
ENTRY = re.compile(r"^\s*-\s*(?:\[[ xX]\]\s*)?((?:FB|Q|FR|AC|PQ)-\d+)\b", re.M)
QUESTION = re.compile(r"^\s*-\s*\[ \]\s*\*\*", re.M)          # open questions without an ID
for raw in ev.get("paths") or []:
    p = raw if os.path.isabs(raw) else os.path.join(base, raw)
    if not p.endswith(".md") or "pipeline" not in p.split(os.sep):
        continue
    cur = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    have = set(ENTRY.findall(cur))
    if QUESTION.search(content) or any(x not in have for x in ENTRY.findall(content)):
        sys.exit(0)                                             # a new entry written by hand
sys.exit(1)
```
FR / AC / PQ, open questions Q-n and feedback FB-n get their numbering and format from the script, so programs and the UI can read them back:

- Append: `./loom add <ID> <entry> k=v …` (`./loom add <ID>` lists the available entries and formats), e.g. `./loom add BUILD-0003 fb severity=major text="…" suggest=to-fix why="…"`, `./loom add THREAD-0002 question title="…" by=<you> from=TASK-0004 text="…"`.
- Check / write destination: `./loom resolve <ID>#Q-1 "answer"`; deriving a task or thread from feedback uses `--from BUILD-0003#FB-2`, and the destination is written back automatically.
- Problems you run into, small changes a human asks for in passing: `./loom report "<symptom>"`, which picks the build, numbers it and writes the source for you.

Without a ledger (deliverables in the workspace's `pipeline/`), rewording an existing entry can be edited directly, keeping its ID; with a ledger, `.ledger/` is a read-only snapshot, and a section is changed with `./loom write <ID> <section>`.
