---
title: After a turn about a deliverable, write the human's decisions back
trigger:
  events: [stop]
  content: ['\b[A-Z][A-Z0-9]*-[0-9]+\b']
deliver:
  as: inject
topic: loom.checkpoint
examples:
  - expect: hit
    event: {kind: stop, content: "Done: THREAD-1's parry window is now 0.2 s, as you said."}
  - expect: miss
    event: {kind: stop, content: "OK, the dash distance is now 4 tiles."}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom next'}
---
```python3 jitr-judge
# Remind only inside a Loom project, and only when the last reply names a deliverable that exists there (prefixes are declared by practices, so ask ./loom)
import json, os, re, subprocess, sys
root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
loom = os.path.join(root, "loom")
if not root or not os.access(loom, os.X_OK) or not os.path.isfile(os.path.join(root, "loom.lock")):
    sys.exit(1)
for i in dict.fromkeys(re.findall(r"\b[A-Z][A-Z0-9]*-[0-9]+\b", json.load(sys.stdin).get("content") or "")):
    if subprocess.run([loom, "show", i], cwd=root, capture_output=True).returncode == 0:
        sys.exit(0)
sys.exit(1)
```
Wrap-up reconciliation: your last reply named deliverables. Did the human make decisions on them this turn that haven't become changes yet (adjusting the spec or values, answering a question, changing scope, asking for a small change)? If so, write them back now: one command per deliverable, all of this turn's entries in it, only to a deliverable someone named (never one guessed from the content; no named target, nothing written); something that looks new may be offered to the human, and is created only when they ask. `./loom checkpoint` lists where each kind of decision goes and the deliverables this session wrote. If not, ignore this.
