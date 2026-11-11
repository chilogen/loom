"""End-of-session reconciliation (./loom checkpoint) and timeline view (./loom history): both computed from the git history of the ledger and the code, not stored separately.
Every write to a deliverable (including record lines from ./loom add) is a ledger commit, and the commit gives the time and author; human judgments also record their provenance (by hand / by proxy)."""
from __future__ import annotations

import datetime as _dt
import re

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .entries import *  # noqa: F401,F403
from .registry import *  # noqa: F401,F403
from .pipeline import *  # noqa: F401,F403

RECONCILE = """Write the decisions the human made in this conversation back into deliverables one by one (what's said in conversation doesn't count):
  Adjusted the spec (experience goals, values, scope, AC)    → the thread's ## Spec, then ./loom add <THREAD> log event="…" by=<human>
  Answered an open question                          → ./loom resolve <THREAD>#Q-n "<answer> (<human>)"
  Gave feedback on feel in the prototype                      → ./loom add <THREAD> tuning change="…" said="<their words>"
  Asked for a small change, reported a problem            → ./loom report "<symptom>" --said-by <human> --suggest …
  Settled a long-lived decision                    → ./loom new decision "<title>", for a human to decide
  Settled a convention the whole team should follow                → project/tech-stack.md or project/AGENTS.project.md (human confirms)
  Can't tell where it belongs                        → ask a human
Decisions already turned into changes (new tasks, commits) are recorded by their basis; no need to write them again."""


def cmd_checkpoint(reg: Registry, a):
    reg.ledger.refresh()                                  # save manual edits first
    led = reg.ledger
    touched: list[str] = []
    if led.enabled and (led.path / ".git").exists():
        email = git("config", "user.email", cwd=reg.root, check=False).stdout.strip()
        marks = git("log", "-1", "--format=%H", "--fixed-strings", "--grep=[loom] checkpoint",
                    *([f"--author={email}"] if email else []), cwd=led.path, check=False).stdout.strip()
        rng = [f"{marks}..HEAD"] if marks else ["--since=12 hours ago"]
        files = git("log", *rng, *([f"--author={email}"] if email else []), "--name-only", "--format=",
                    cwd=led.path, check=False).stdout.split()
        pl = Pipeline(reg)
        by_path = {pl.rel(d.path): d for d in pl.docs.values()}
        for f in dict.fromkeys(files):
            d = by_path.get(os.path.relpath(led.path / f, reg.root))
            if d:
                touched.append(f"  {d.id:<13} [{d.status}] {d.meta.get('title', '')}")
    print("# End-of-session reconciliation\n")
    print("Deliverables written this session:\n" + ("\n".join(touched) if touched else "  (none)") + "\n")
    print(RECONCILE)
    if led.mark("checkpoint"):
        print("\nCheckpoint recorded on the ledger (the next reconciliation counts from here).")


# ---------------------------------------------------------------- history
LOG_FMT = ("%ct%x1f%an%x1f%s%x1f%(trailers:key=Loom-Harness,valueonly,separator=%x2c)"
           "%x1f%(trailers:key=Loom-Source,valueonly,separator=%x2c)")


def _commits(cwd, *args) -> list[tuple[str, str, str, str]]:
    r = git("log", f"--format={LOG_FMT}", *args, cwd=cwd, check=False)
    out = []
    for line in r.stdout.splitlines():
        parts = line.split("\x1f")
        if len(parts) == 5:
            ts, who, subj, harness, source = parts
            if source.strip():                           # how a human judgment came about: by hand, or stated by an Agent by proxy
                subj += f"  [{source.strip()}]"
            when = _dt.datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d %H:%M")
            out.append((when, who, subj, harness.strip()))
    return out[::-1]                                     # git log is newest first; the timeline goes oldest to newest, keeping commit order within the same minute


def cmd_history(reg: Registry, a):
    if bool(a.id) == bool(a.since):
        die("usage: ./loom history <ID>, or ./loom history --since <YYYY-MM-DD>")
    reg.ledger.refresh()
    pl = Pipeline(reg)
    rows: list[tuple[str, str, str, str]] = []
    since = a.since or "0000-00-00"
    led, code_git = reg.ledger, is_git(reg.root)
    ledger_cwd = led.path if led.enabled and (led.path / ".git").exists() else (reg.root if code_git else None)
    ledger_exclude = [f"--exclude={led.branch}"] if led.enabled else []   # paired with --branches: the pattern has no refs/heads/
    if a.id:
        d = pl.get(a.id)
        ids = [d.id] + ([t.id for t in tasks_of(pl, d)] if d.kind == "thread" else [])
        if ledger_cwd:
            for x in (pl.docs[i] for i in ids):
                rows += [(w, "ledger", who, s + (f"  ({h})" if h else "")) for w, who, s, h in
                         _commits(ledger_cwd, "--follow", "--", str(x.path))]
        if code_git:
            grep = [f"--grep=[{x}]" for x in ids]
            rows += [(w, "code", who, s + (f"  ({h})" if h else "")) for w, who, s, h in
                     _commits(reg.root, *ledger_exclude, "--branches", "--tags", "--fixed-strings", *grep)]
    else:
        if ledger_cwd and led.enabled:
            rows += [(w, "ledger", who, s + (f"  ({h})" if h else "")) for w, who, s, h in
                     _commits(ledger_cwd, f"--since={since} 00:00")]
        if code_git:
            rows += [(w, "code", who, s + (f"  ({h})" if h else "")) for w, who, s, h in
                     _commits(reg.root, *ledger_exclude, "--branches", "--tags", f"--since={since} 00:00")]
    rows = [r for r in rows if not re.search(r"\[loom\] checkpoint", r[3])]
    rows.sort(key=lambda r: r[0])
    for when, src, who, what in rows:
        print(f"{when}  {src}  {who:<14} {what}")
    if not rows:
        print("(no records)")
