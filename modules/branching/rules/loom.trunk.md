---
title: main only takes merges from ./loom finish
trigger:
  events: [tool]
  tools: [shell]
  shell: ['\bgit\b[^|;&]*\b(commit|merge|cherry-pick|am|revert|rebase|pull)\b']
deliver:
  as: block
topic: loom.trunk
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'git commit -m "[TASK-0003] dash"'}
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'git checkout main && git merge task/TASK-0003-dash'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git status'}
---
```python3 jitr-judge
{{include:_lib/gitsteps.py}}

MAIN = {{cfg.main|py}}
for here, branch, sub, _ in steps(EV):
    if sub in ("commit", "merge", "cherry-pick", "am", "revert", "rebase", "pull") and branch == MAIN \
            and git(here, "rev-parse", "-q", "--verify", "HEAD") is not None:   # the repository's first commit isn't blocked
        sys.exit(0)
sys.exit(1)
```
You're on main. Work happens on thread or task branches: `./loom start <ID>` (for a task, adding `--as <role>` claims it); merge with `./loom finish <ID>`, which checks review and gates. There are no branches without a deliverable: to fix a bug or make a small or infrastructure change, first record it as feedback with `./loom report "<symptom>"`, and do it as a task after triage.
