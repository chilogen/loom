"""Claims: ./loom claim, and whether a claim is still alive (how long it may go quiet before it's suspected interrupted).

Which kinds of deliverable can be claimed is declared by the kind: claim = { from, to, log }. from is the status (or list of statuses) it can be
claimed in; to, if given, is the status claiming moves it to (claiming is starting); without to, claiming only records who (the owner).
"""
from __future__ import annotations

import os
import time

from .base import die, git, is_git, worktree_of
from .document import Doc
from .registry import Registry
from .pipeline import Pipeline
from .orders import active, order_file, order_of_token, read_order
from .work import record


# ---------------------------------------------------------------- claim activity
def last_activity(pl: Pipeline, d: Doc) -> float:
    """When the claimant last left a trace (Unix seconds): the last write to this document in the ledger, the last commit on its branch,
    uncommitted changes in a worktree that has it checked out, taking the latest of the three. No separate heartbeat — these are traces naturally left by doing the work."""
    reg, ts = pl.reg, []
    if reg.ledger.enabled:
        out = git("log", "-1", "--format=%ct", reg.ledger.ref, "--", d.path.relative_to(reg.ledger.path).as_posix(),
                  cwd=reg.root, check=False).stdout.strip()
        ts += [int(out)] if out else []
    else:
        ts.append(d.path.stat().st_mtime)
    branch = str(d.meta.get("branch") or "")
    if branch and is_git(reg.root):
        out = git("log", "-1", "--format=%ct", f"refs/heads/{branch}", "--", cwd=reg.root, check=False).stdout.strip()
        ts += [int(out)] if out else []
        wt = worktree_of(reg.root, branch)
        if wt:
            for line in git("status", "--porcelain", cwd=wt, check=False).stdout.splitlines():
                p = wt / line[3:].split(" -> ")[-1].strip('"')
                if p.exists():
                    ts.append(p.stat().st_mtime)
    return max(ts, default=0.0)


def stale_after(reg: Registry) -> float:
    """How long a claim may go quiet before it's suspected interrupted (seconds); setting stale_after_hours (loom.toml [settings]), overridden by env var LOOM_STALE_AFTER_HOURS."""
    hours = os.environ.get("LOOM_STALE_AFTER_HOURS", "").strip() \
        or reg.setting("stale_after_hours")
    return float(hours) * 3600


def idle_text(seconds: float) -> str:
    m = int(seconds // 60)
    return f"{m} min" if m < 120 else f"{m // 60} h"


def claimable(c: dict) -> list[str]:
    """The statuses a deliverable can be claimed in: from (one or a list), plus to if claiming moves it there (a takeover happens there)."""
    f = c.get("from") or []
    return [*([f] if isinstance(f, str) else f), *([c["to"]] if c.get("to") else [])]


def claimed(c: dict, d: Doc) -> bool:
    """Someone is on it: it has an owner, and if claiming moves status, it is in that status (an owner left over in from doesn't count)."""
    return bool(d.meta.get("owner")) and (d.status == c["to"] if c.get("to") else d.status in claimable(c))


def claim(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    c = reg.kinds[d.kind].get("claim")
    if not c:
        die(f"kind {d.kind} can't be claimed")
    token = os.environ.get("LOOM_ORDER", "").strip()
    held = order_of_token(reg, token)
    if held.get("id") == d.id:                    # holding this deliverable's order: the claim already happened when the order was taken, and the identity is the order's role
        a.as_ = held["as"]
    owner = d.meta.get("owner") or ""
    theirs = read_order(reg, d.id, owner) if owner else {}
    # The claimant is whoever took the order: a session not holding that order counts as someone else even under the same name (checked when the order was taken, not again)
    ordered = active(theirs) and theirs.get("token") != token and not getattr(a, "by_order", False)
    took = ""
    if claimed(c, d) and (owner != a.as_ or ordered) and not a.force:
        idle, limit = time.time() - last_activity(pl, d), stale_after(reg)
        if not a.takeover:
            die(f"{d.id} is already claimed by {owner} (activity {idle_text(idle)} ago)")
        if idle < limit:
            die(f"{d.id}'s claimant {owner} had activity {idle_text(idle)} ago, less than {idle_text(limit)}; can't take over")
        took = f"took over from {owner} (quiet for {idle_text(idle)})"
        if ordered:                               # the claim was taken over, so the predecessor's order is void: the old token can no longer post
            order_file(reg, d.id, owner).unlink()
    if d.status not in claimable(c) and not a.force:
        die(f"{d.id} has status {d.status}; it can't be claimed")
    pending = pl.pending_deps(d)
    if pending and not a.force:
        die(f"{d.id}: dependencies unfinished: {', '.join(pending)}")
    pl.transition(d, {"owner": a.as_, **({"status": c["to"]} if c.get("to") else {})})
    if took and c.get("log"):                     # a takeover is logged in the kind of entry the kind declares
        record(reg, d, c["log"], {"by": a.as_, "text": took})
    print(f"{d.id} claimed by {a.as_}" + (f": {took}" if took else ""))
