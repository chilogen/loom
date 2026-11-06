"""Small fixes: ./loom report records change requests that don't come from the spec as feedback (FB); ownership view of fixes; pulling one FB out of a batch."""
from __future__ import annotations

import argparse
import os
import re
import subprocess

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .entries import *  # noqa: F401,F403
from .registry import *  # noqa: F401,F403
from .pipeline import *  # noqa: F401,F403
from .deliverables import _new

CRITERIA = """Criteria (if you can't tell, hand it to a human: no --said-by, wait for human triage):
  Behavior deviates from the spec (there's a matching FR / AC, and it came out differently)  → to-fix
  The fix would change the experience or values                           → new thread
  No matching spec entry can be found                           → new thread
  Problems seen in a prototype aren't feedback: write them into that thread's tuning log or open questions"""


def cmd_report(reg: Registry, a):
    if a.said_by and not a.suggest:
        die("what a human asks for in person is triaged on the spot: write the destination with --suggest.\n" + CRITERIA)
    reg.ledger.write(lambda: _report(reg, a), f"report {a.text[:40]}")


def main_head(reg: Registry) -> str:
    if not is_git(reg.root):
        return ""
    main = reg.config.get("module", {}).get("branching", {}).get("main", "main")
    r = git("rev-parse", "--short", "--verify", "-q", main, cwd=reg.root, check=False)
    return r.stdout.strip() if r.returncode == 0 else ""


def _report(reg: Registry, a):
    pl = Pipeline(reg)
    e = reg.entry("build", "fb")
    suggest = a.suggest or "to-fix"
    if suggest not in e.enums.get("suggest", [suggest]):
        die(f"--suggest can only be: {' / '.join(e.enums['suggest'])}\n{CRITERIA}")
    by = a.by or os.environ.get("LOOM_AGENT", "").strip() or actor()
    why = a.why or (f"{a.said_by} asked for it in person" if a.said_by else "")
    if not why:
        die("--why \"<why you suggest this destination, against the criteria below>\"\n" + CRITERIA)
    if a.build:
        b = pl.get(a.build)
        if b.kind != "build":
            die(f"{a.build} isn't a build")
    elif builds := pl.of("build"):
        b = max(builds, key=lambda x: x.id)              # no build specified: attach to the latest
    else:                                                 # no build at all yet: make the first one for main
        sha = main_head(reg)
        ns = argparse.Namespace(kind="build", title=f"main {sha}".strip(), from_=None, slug=None,
                                set=[f"commit={sha}"] if sha else None)
        b = _new(reg, ns, quiet_hooks=True)
        print(f"  ↳ no build at all yet: created {b.id} for main (→ loom-integrator builds it)")
        pl = Pipeline(reg)
        b = pl.get(b.id)
    source = f"raised by {a.said_by}" if a.said_by else f"found by {by}"
    ref, line = entry_add(b, e, {"severity": a.severity, "text": f"{a.text} ({source})", "suggest": suggest,
                                 "why": why, "at": a.at or ""})
    save_doc(b, {"updated": today()})
    print(f"{b.id}#{ref}  {line}")
    if not a.said_by:
        print("  ↳ waiting for human triage (listed by ./loom next human). Carry on with what you're doing; don't start changing it.")
    elif suggest == "to-fix":
        entry_resolve(b, ref, f"to-fix ({a.said_by})", reg)
        save_doc(b, {"updated": today()})
        print(f"  ↳ triaged as to-fix: planning will bundle it with similar to-fix items into a task (./loom next production)")
    elif suggest == "new thread":
        ns = argparse.Namespace(kind="thread", title=a.text, from_=[f"{b.id}#{ref}"], slug=None, set=None)
        t = _new(reg, ns, triaged_by=a.said_by, quiet_hooks=True)
        print(f"  ↳ the core experience is left for {a.said_by} to write in their own words (./loom show {t.id})")
    else:
        entry_resolve(b, ref, f"ignore: {why} ({a.said_by})", reg)
        save_doc(b, {"updated": today()})
    print(CRITERIA)


# ---------------------------------------------------------------- ownership view (computed, not written)
def is_ancestor(root, a: str, b: str) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root, capture_output=True).returncode == 0


def build_fixes(reg: Registry, pl: Pipeline, b: Doc) -> list[Doc]:
    """Fixes included in this release: fix tasks in this build's commits but not in the previous build's; without git, look at the build's from."""
    fix_tasks = [t for t in pl.of("task", "done") if task_fbs(pl, t)]
    commit = str(b.meta.get("commit") or "")
    if not (commit and is_git(reg.root) and git("cat-file", "-e", commit, cwd=reg.root, check=False).returncode == 0):
        return [t for t in fix_tasks if t.id in b.lst("from")]
    prev = [x for x in pl.of("build") if x.id < b.id and x.meta.get("commit")]
    prev_commit = str(max(prev, key=lambda x: x.id).meta["commit"]) if prev else ""
    out = []
    for t in fix_tasks:
        m = re.search(r"@(\w+)$", str(t.meta.get("merged") or ""))
        if m and is_ancestor(reg.root, m.group(1), commit) and not (prev_commit and is_ancestor(reg.root, m.group(1), prev_commit)):
            out.append(t)
    return out


def _fix_row(pl: Pipeline, t: Doc) -> str:
    refs = ", ".join(f"{b.id}#{it['fields']['id']}" for b, it in task_fbs(pl, t))
    return f"  {t.id:<11} [{t.status}] {t.meta.get('title', '')} — {refs}"


def fixes_view(reg: Registry, pl: Pipeline, d: Doc) -> str:
    if d.kind == "thread":
        rows = [_fix_row(pl, t) for t in tasks_of(pl, d) if task_fbs(pl, t)]
        return "# Fixes (tasks from feedback, attached to this thread)\n" + "\n".join(rows) if rows else ""
    if d.kind == "build":
        rows = [_fix_row(pl, t) for t in build_fixes(reg, pl, d)]
        return "# Fixes included in this release\n" + "\n".join(rows) if rows else ""
    return ""


# ---------------------------------------------------------------- pull one FB out of a batch (called by branching's ./loom pluck)
def unbundle(reg: Registry, task_id: str, ref: str, why: str, by: str):
    """Ledger side: remove this task from the FB's destination and put it back to to-fix; the task's from no longer contains unrelated builds; log a line of progress."""
    pl = Pipeline(reg)
    t = pl.get(task_id)
    fbs = task_fbs(pl, t)
    hit = next(((b, it) for b, it in fbs if f"{b.id}#{it['fields']['id']}" == ref), None)
    if hit is None:
        have = ", ".join(f"{b.id}#{it['fields']['id']}" for b, it in fbs) or "none"
        die(f"{task_id} doesn't include {ref} (it includes: {have})")
    if len(fbs) == 1:
        die(f"{task_id} has only {ref} left: send the whole task back to the implementer instead of pulling it out")
    b, it = hit
    parts = [p.strip() for p in it["fields"]["route"].split(",")]
    gone = [p for p in parts if p.startswith(task_id)]
    keep = [p for p in parts if not p.startswith(task_id)]
    m = re.search(r"\(triaged by (.+?)\)", "".join(gone))
    route = ", ".join(keep) or (f"to-fix ({m.group(1)})" if m else "to-fix")
    entry_resolve(b, it["fields"]["id"], route, reg)
    save_doc(b, {"updated": today()})
    pl = Pipeline(reg)
    t = pl.get(task_id)
    still = {x.id for x, _ in task_fbs(pl, t)}
    froms = [x for x in t.lst("from") if x != b.id or x in still]
    entry_add(t, reg.entry("task", "progress"), {"by": by, "text": f"pulled out {ref}, sent back to to-fix: {why}"})
    save_doc(t, {"from": froms, "updated": today()})
    print(f"  ↳ {ref} → {route}; {task_id} from={format_value(froms)}")
