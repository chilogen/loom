---
title: At the end of a turn, write the human's decisions back into deliverables
trigger:
  events: [stop]
deliver:
  as: inject
topic: loom.checkpoint
examples:
  - expect: hit
    event: {kind: stop, content: "OK, the dash distance is now 4 tiles."}
  - expect: miss
    event: {kind: tool, tool: shell, shell: './loom next'}
---
```sh jitr-judge
# Remind only inside a Loom game repository
r=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1
[ -x "$r/loom" ] && [ -d "$r/.loom" ]
```
Wrap-up reconciliation: did the human make decisions this turn that haven't become changes yet (verbally adjusting the spec or values, answering a question, changing scope, asking for a small change)? If so, write them back into deliverables one by one now; what's said in conversation doesn't count; `./loom checkpoint` lists where to write them back and the deliverables this session wrote. If not, ignore this.
