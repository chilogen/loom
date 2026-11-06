---
title: Production code is written only on claimed task branches of finalized threads
trigger:
  events: [tool]
  tools: [write, edit]
  paths: ['game/**', 'tools/**', 'assets/**', '.worktrees/*/game/**', '.worktrees/*/tools/**', '.worktrees/*/assets/**']
deliver:
  as: block
topic: loom.code-branch
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [game/combat/dash.gd], content: "extends Node"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [prototypes/THREAD-0001-dash/main.js], content: "let x = 1"}
---
```sh jitr-judge
# Needs to read the ledger / asset cache, so loom judges it. Not a git repository: not applicable; loom not found or judgment error: exit code 2 (delivered anyway, not blocked)
r=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1
[ -x "$r/loom" ] || { echo "$r/loom not found" >&2; exit 2; }
exec "$r/loom" branch-guard code
```
`game/` `tools/` `assets/` are written only per a finalized spec or triaged feedback: first claim the task and enter its branch, `./loom start TASK-xxxx --as <role> --worktree`. To fix a bug or make a small change, first `./loom report "<symptom>"`; don't change it directly. While a thread is still in the prototype stage, code goes in `prototypes/<thread ID>-*/`.
