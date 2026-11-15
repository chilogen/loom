"""./loom history: timeline view, computed from the git history of the ledger and the code, not stored separately.
Every write to the ledger is a commit, and the commit gives the time and author; what it did is read only from trailers (Loom-Id, Loom-Event…),
So you can take things by deliverable and filter across deliverables by event and by person. Human judgments also record their provenance (by hand / by proxy).
Consecutive entry events of the same kind on the same deliverable (several said entries recorded in a row) are folded into one line stating the count; the history itself isn't merged."""
from __future__ import annotations

import datetime as _dt

from ..ledger.base import die, git, is_git
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline


# ---------------------------------------------------------------- history
TRAILERS = ["Loom-Id", "Loom-Event", "Loom-Entry", "Loom-Count", "Loom-Source", "Loom-Harness", "Loom-Gate-By",
            "Loom-Agent", "Loom-Session"]
LOG_FMT = "%H%x1f%ct%x1f%an%x1f%s" + "".join(f"%x1f%(trailers:key={t},valueonly,separator=%x2c)" for t in TRAILERS) + "%x1e"
SOURCE = {"by-hand": "by hand", "by-proxy": "by proxy"}        # how a human judgment came about: by hand, or stated by an Agent by proxy


def _commits(cwd, *args) -> list[dict]:
    r = git("log", f"--format={LOG_FMT}", *args, cwd=cwd, check=False)
    out = []
    for rec in r.stdout.split("\x1e"):
        parts = rec.strip("\n").split("\x1f")
        if len(parts) != 4 + len(TRAILERS):
            continue
        sha, ts, who, subj, *tr = parts
        c = {"sha": sha, "ts": int(ts), "who": who, "subject": subj}
        c.update({t.removeprefix("Loom-").lower().replace("-", "_"): v.strip() for t, v in zip(TRAILERS, tr)})
        c["ids"] = [i.strip() for i in c["id"].split(",") if i.strip()]
        out.append(c)
    return out[::-1]                                     # git log is newest first; the timeline goes oldest to newest, keeping commit order within the same minute


def _row(c: dict, src: str) -> tuple:
    when = _dt.datetime.fromtimestamp(c["ts"]).strftime("%Y-%m-%d %H:%M")
    subj = c["subject"]
    if c.get("source"):
        subj += f"  [{SOURCE.get(c['source'], c['source'])}]"
    if src == "ledger" or c.get("harness") or c.get("session"):
        source = c.get("harness") or "unknown"
        if session := c.get("session"):
            source += f", session={session}"
        subj += f"  ({source})"
    return (c["ts"], when, src, c["who"], subj)


def fold(commits: list[dict]) -> list[dict]:
    """Fold consecutive appends only when the deliverable, person and posting source match."""
    out: list[dict] = []
    for c in commits:
        key = (c["ids"][:1], c.get("entry"), c["subject"], c["who"],
               c.get("harness"), c.get("session")) if c.get("event") == "entry" else None
        n = int(c.get("count") or 1)
        if key and out and out[-1].get("_key") == key:
            prev = out[-1]
            prev["_n"] += n
            prev["ts"] = c["ts"]
            continue
        out.append(dict(c, _key=key, _n=n))
    for c in out:
        if c["_key"] and c["_n"] > 1:
            c["subject"] += f"  ({c['_n']} entries)"
    return out


def cmd_history(reg: Registry, a):
    if not (a.id or a.since or a.event or a.by):
        die("usage: ./loom history <ID> | --since <YYYY-MM-DD> | --event <event> | --by <person> (can be combined)")
    reg.ledger.refresh()
    pl = Pipeline(reg)
    led = reg.ledger
    since = [f"--since={a.since} 00:00"] if a.since else []
    ids = set()
    if a.id:
        d = pl.get(a.id)
        ids = {d.id} | {t.id for t in pl.parts(d)}       # along with the deliverables composing it
    rows: list[tuple] = []
    if led.enabled and led.head():
        commits = [c for c in _commits(reg.root, *since, led.ref)
                   if (not ids or ids & set(c["ids"]))
                   and (c.get("event") == a.event if a.event else c.get("event") != "checkpoint")   # checkpoint: empty marks older engines left on the ledger; kept, not shown
                   and (not a.by or a.by in (c["who"], c.get("gate_by"), c.get("agent")))]
        rows += [_row(c, "ledger") for c in fold(commits)]
    elif a.event or a.by:
        die("filtering by event and by person works on the ledger: there's no shared ledger here")
    if is_git(reg.root) and not (a.event or a.by):      # code commits: all branches and tags; when taking by deliverable, find those with [ID] in the title
        grep = ["--fixed-strings", *(f"--grep=[{x}]" for x in sorted(ids))] if ids else []
        rows += [_row(c, "code") for c in _commits(reg.root, *since, "--branches", "--tags", *grep)]
    rows.sort(key=lambda r: r[0])
    for _, when, src, who, what in rows:
        print(f"{when}  {src}  {who:<14} {what}")
    if not rows:
        print("(no records)")
