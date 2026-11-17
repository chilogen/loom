---
title: After changing the framework, wrap up — run the scenarios, leave no loose ends
trigger:
  events: [stop]
deliver:
  as: inject
topic: loom-dev.wrap-up
examples:
  - expect: hit
    event: {kind: stop, content: "The output of next has been fixed."}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git status'}
---
```sh jitr-judge
# Remind only inside the framework repository, when framework content has uncommitted changes
r=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1
[ -f "$r/loom.py" ] && [ -d "$r/scenarios" ] || exit 1
git -C "$r" status --porcelain -- loom.py loomkit core modules scenarios project | grep -q .
```
Framework content has uncommitted changes. Before wrapping up, confirm, ignoring any already done:

- The scenarios at hand pass, run by name through `scenarios/run`; the full suite runs once, when the deliverable lands (done / fixed), and only that run counts.
- Implemented a scenario from `scenarios/todo/`: move it to `scenarios/` (the Scenarios or Guard section names it by file name alone, so it stays as approved); write the results into the sources that get generated out (the practice's `AGENTS.base.md`, roles, guides, rules), and sync the module's `docs/`.
- This time's said words, thoughts, changes and results were recorded in this work's requirement (`./loom add <REQ> said|thought|change|result …`); what's left undone or undecided was recorded as its "Left undone", each with a destination — another requirement.
- The engine changed and landed: for this repository itself to use the new version, `./loom upgrade` cuts a new version on the landed commit without running the scenarios again (cut only at a moment the human knows about).
