---
title: commit messages on thread and task branches start with [ID]
trigger:
  events: [tool]
  tools: [shell]
  shell: ['\bgit\b.*\bcommit\b']
deliver:
  as: block
topic: loom.commit-message
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'git commit -m "implement dash"'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git log --oneline'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git commit --fixup abc1234'}
---
```python3 jitr-judge
{{include:_lib/gitsteps.py}}

msg = commit_message(EV.get("shell") or "")
for _, branch, sub, _ in steps(EV):
    if sub == "commit" and branch and re.match(r"^(thread|task)/[A-Z]+-\d{4}", branch) \
            and msg is not None and not re.match(r"^\[[A-Z]+-\d{4}\]", msg):
        sys.exit(0)
sys.exit(1)
```
Commit messages start with the ID of the deliverable the branch belongs to, such as `[TASK-0003] implement dash displacement`, so every commit traces back to its basis. Commit as often as you like on a task branch; `./loom finish` squashes it into one commit on merge.
