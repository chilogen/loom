---
title: Remind to upload added or changed assets before stopping
trigger:
  events: [stop]
deliver:
  as: inject
topic: loom.assets-unpushed
examples:
  - expect: hit
    event: {kind: stop, content: "The dash sound has been replaced."}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git status'}
---
```sh jitr-judge
# Needs to read the ledger / asset cache, so loom judges it. Not a git repository: not applicable; loom not found or judgment error: exit code 2 (delivered anyway, not blocked)
r=$(git rev-parse --show-toplevel 2>/dev/null) || exit 1
[ -x "$r/loom" ] || { echo "$r/loom not found" >&2; exit 2; }
exec "$r/loom" assets dirty
```
The workspace has added or changed assets not yet uploaded: run `./loom assets push`, then commit `assets.manifest` with the related code, or others and other workspaces can't get them.
