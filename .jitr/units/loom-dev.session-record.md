---
title: Commits carry a session — this work's asks, thoughts, changes, results
trigger:
  events: [tool]
  tools: [shell]
  shell: ['\bgit\b.*\bcommit\b']
deliver:
  as: block
topic: loom-dev.session-record
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'git commit -m "remove the changelog"'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git log --oneline'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'echo "git add first, then git commit" > notes.txt'}
---
```python3 jitr-judge
import json, os, re, subprocess, sys
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
cmd = ev.get("shell") or ""
cwd = ev.get("cwd") or os.getcwd()

def git(*a):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    return r.stdout.split("\n") if r.returncode == 0 else []

# Only commits in command position count: scripts written into files (heredoc) and text in quotes don't
bare = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", "", cmd, flags=re.S)
bare = re.sub(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"", "''", bare)
if not re.search(r"(?:^|[;&|(]|\b(?:then|do|else)\b)\s*git\s+(?:-[cC]\s+\S+\s+)*commit\b", bare):
    sys.exit(1)

root = (git("rev-parse", "--show-toplevel") or [""])[0]
if not root or not (os.path.isfile(f"{root}/loom.py") and os.path.isdir(f"{root}/scenarios")):
    sys.exit(1)                                   # only concerns the framework repository
names = git("diff", "--cached", "--name-only")    # what this commit brings
if re.search(r"\bcommit\b.*\s-(?:-all\b|[a-zA-Z]*a)", bare):
    names += git("diff", "--name-only")           # git commit -a also brings changes to tracked files
names += git("diff", "--name-only", "main...HEAD")  # what's already committed on this branch: one thing needs only one copy
has = any(re.match(r"sessions/(?!_)[^/]+", n) for n in names)
sys.exit(1 if has else 0)
```
This commit (and the commits already on this branch) has no session. One per piece of work (small things the human agreed to fold in go in the same one); add it now and commit again: for a simple piece of work copy `sessions/_template.md` to `sessions/<date>-<short-name>.md`; for a complex one copy `sessions/_template/` to `sessions/<date>-<short-name>/`. Fill in the template: the human's own words, your thoughts and dropped approaches, what changed, results and status. Once filled, `git add` it and put it in the same commit as the changes.
