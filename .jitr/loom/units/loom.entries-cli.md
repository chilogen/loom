---
title: Append numbered entries with ./loom add and set destinations with resolve
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['.ledger/**', '**/.ledger/**', 'pipeline/**', 'requirements/**', 'builds/**']
deliver:
  as: block
topic: loom.ledger
examples:
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/builds/BUILD-3-v0-3-0.md], content: "- FB-4 [major] Cooldown isn't visible"}
  - expect: hit
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/requirements/REQ-2-x.md], content: "- [ ] **Cue type**: flash or sound?"}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [.ledger/requirements/REQ-2-x.md], content: "### Experience\nThe player dashes through the bullet curtain at the last moment."}
  - expect: miss
    event: {kind: tool, tool: edit, effect: edit, paths: [game/feedback.gd], content: "- FB-4 [major] x"}
---
```python3 jitr-judge
import json, os, re, sys
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
base = ev.get("root") or ev.get("cwd") or os.getcwd()
content = ev.get("content") or ""
ENTRY = re.compile(r"^\s*-\s*(?:\[[ xX]\]\s*)?((?:FB|Q|L)-\d+)\b", re.M)
QUESTION = re.compile(r"^\s*-\s*\[ \]\s*\*\*", re.M)          # open questions without an ID
for raw in ev.get("paths") or []:
    p = raw if os.path.isabs(raw) else os.path.join(base, raw)
    if not p.endswith(".md") or not {".ledger", "pipeline", "requirements", "builds"} & set(p.split(os.sep)):
        continue
    cur = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    have = set(ENTRY.findall(cur))
    if QUESTION.search(content) or any(x not in have for x in ENTRY.findall(content)):
        sys.exit(0)                                             # a new entry written by hand
sys.exit(1)
```
Open questions Q-n, what's left undone L-n and feedback FB-n get their numbering and format from the script, so programs and the UI can read them back:

- Append: `./loom add <ID> <entry> k=v …` (`./loom add <ID>` lists the available entries and formats), e.g. `./loom add REQ-2 question text="…"`, `./loom add BUILD-3 fb severity=major text="…"`.
- Check / write destination: `./loom resolve <ID>#Q-1 "answer"`; deriving a defect or requirement from an entry uses `--from BUILD-3#FB-2`, and the destination is written back automatically.

Without a ledger (deliverables in the workspace's `pipeline/`), rewording an existing entry can be edited directly, keeping its ID; with a ledger, `.ledger/` is a read-only snapshot, and a section is changed with `./loom write <ID> <section>`.
