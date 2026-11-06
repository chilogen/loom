---
title: Large files stay out of git, going through the asset manifest
trigger:
  events: [tool]
  tools: [shell]
  shell: ['\bgit\s+add\b.*\s(-f|--force)\b']
deliver:
  as: block
topic: loom.assets
examples:
  - expect: hit
    event: {kind: tool, tool: shell, shell: 'git add -f assets/sfx/parry.wav'}
  - expect: miss
    event: {kind: tool, tool: shell, shell: 'git add assets.manifest game/combat/dash.gd'}
---
```python3 jitr-judge
import fnmatch, json, os, re, shlex, subprocess, sys
ev = json.load(sys.stdin)
ev = ev.get("event", ev)
TRACK, KEEP = {{cfg.track|py}}, {{cfg.keep|py}}


def match(rel, pats):
    return any(fnmatch.fnmatch(rel, p) if "/" in p else fnmatch.fnmatch(rel.rsplit("/", 1)[-1], p) for p in pats)


cwd = ev.get("cwd") or os.getcwd()
top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True, text=True).stdout.strip() or cwd
for part in re.split(r"&&|\|\||;|\n", ev.get("shell") or ""):
    try:
        words = shlex.split(part)
    except ValueError:
        words = part.split()
    if len(words) < 3 or words[0] != "git" or "add" not in words:
        continue
    args = words[words.index("add") + 1:]
    if not {"-f", "--force"} & set(args):
        continue
    for a in (x for x in args if not x.startswith("-")):
        p = os.path.join(cwd, a)
        files = [os.path.join(r, f) for r, _, fs in os.walk(p) for f in fs] if os.path.isdir(p) else [p]
        rels = [os.path.relpath(f, top).replace(os.sep, "/") for f in files]
        if any(match(r, TRACK) and not match(r, KEEP) for r in rels):
            sys.exit(0)
sys.exit(1)
```
These files are managed by the asset manifest and stay out of git: run `./loom assets push` to upload the files, then commit the updated `assets.manifest` with the code.
