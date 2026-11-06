---
title: When the repo path is a symlink, switch PWD to the physical path before jitr
trigger:
  events: [tool]
  tools: [shell]
  shell: ['(?:^|[;&|(]\s*)jitr\s+(?:unit|profile|pack|check|explain)\b']
deliver:
  as: inject
topic: loom-dev.jitr-pwd
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'jitr unit test loom-dev/loom-dev.concept-names'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git status'}
---
```python3 jitr-judge
import json, os, sys
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
cwd = ev.get("cwd") or os.environ.get("PWD") or os.getcwd()
cmd = ev.get("shell") or ""
# Logical and physical paths differ and the command didn't switch PWD first: jitr looks up the profile by the logical path and reports "not applicable / no units found"
sys.exit(0 if os.path.realpath(cwd) != os.path.normpath(cwd) and "pwd -P" not in cmd else 1)
```
This repository's path goes through a symlink: jitr decides the profile scope by the logical path in `$PWD`, while the profile is registered under the physical path, so it reports the profile as not applicable or no units found. First `cd <repository> && export PWD=$(pwd -P) && jitr …`. Units in the rules pack are written `loom/<name>`, and this repository's own are written `loom-dev/<name>`.
