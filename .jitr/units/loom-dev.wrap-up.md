---
title: Wrap up framework changes — run scenarios, update CHANGELOG, clear the roadmap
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
git -C "$r" status --porcelain -- loom.py loomkit core modules migrations scenarios | grep -q .
```
Framework content has uncommitted changes. Before wrapping up, confirm three things, ignoring any already done: `scenarios/run` passes in full; `CHANGELOG.md` has an entry under the current version; if what you implemented is a `ROADMAP.md` item, delete it, write the result into the sources that get generated out, and sync `core/docs/`.
