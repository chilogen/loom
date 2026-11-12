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
git -C "$r" status --porcelain -- loom.py loomkit core modules migrations scenarios sessions | grep -q .
```
Framework content has uncommitted changes. Before wrapping up, confirm three things, ignoring any already done:

- `scenarios/run` passes in full.
- Implemented a scenario from `scenarios/todo/`: move it to `scenarios/`; this work's requirement file should already be in the session (moved in when starting; if it's still in `requirements/`, move it now); write the results into the sources that get generated out and sync `core/docs/`.
- Done only with no loose ends: what's left undone, undecided or uncertain doesn't stay in the session. What can be asked of a human on the spot is asked now; everything else becomes a file in `requirements/`, and the session's results only say where it went.
