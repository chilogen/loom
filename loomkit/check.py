"""./loom check: deliverable format, entry conditions, chains, task basis, module hooks, generated files."""
from __future__ import annotations

import re

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .entries import *  # noqa: F401,F403
from .registry import *  # noqa: F401,F403
from .pipeline import *  # noqa: F401,F403
from .assembly import *  # noqa: F401,F403


# ---------------------------------------------------------------- check
def cmd_check(reg: Registry, a) -> int:
    reg.ledger.refresh()
    pl = Pipeline(reg)
    errors = [f"{pl.rel(p)}: {m}" for p, m in pl.bad]
    warns: list[str] = []
    for d in pl.docs.values():
        k = reg.kinds[d.kind]
        where = pl.rel(d.path)
        E = lambda m: errors.append(f"{where}: {m}")  # noqa: E731
        W = lambda m: warns.append(f"{where}: {m}")  # noqa: E731
        for f in ("id", "title", "status", "created", "updated"):
            if not d.meta.get(f):
                E(f"missing field {f}")
        if not d.path.name.startswith(d.id):
            E(f"file name should start with {d.id}")
        if d.status not in k["statuses"]:
            E(f"invalid status {d.status!r}; valid values: {' '.join(k['statuses'])}")
        for f, allowed in k["enums"].items():
            v = d.meta.get(f)
            if v and v not in allowed:
                E(f"{f}={v!r} is invalid; valid values: {' '.join(allowed)}")
        for msg in pl.entry_problems(d, d.status, live=False):
            E(f"status {d.status}: {msg}")
        for key in ("from", "depends_on", "resolved_by"):
            for x in d.lst(key):
                if x not in pl.docs:
                    E(f"{key} references a nonexistent {x}")
        if k["from_prefixes"] and not any(x.rsplit("-", 1)[0] in k["from_prefixes"] for x in d.lst("from")):
            E(f"from must include at least one {'/'.join(p + '-' for p in k['from_prefixes'])}")
        if g := outdated(reg, d):
            W(f"{g.get('name', g['id'])}: the basis changed after approval; waiting for a human to approve again (./loom next human)")
        blocks = d.blocks()
        have = {b.anchor for b in blocks if b.anchor}
        for tb in template_blocks(reg, d.kind):
            if tb.anchor and tb.anchor not in have:
                E(f"missing section '{'#' * tb.level} {tb.title} <!-- @{tb.anchor} -->'")
        for x in sorted({b.anchor for b in blocks if b.anchor and sum(c.anchor == b.anchor for c in blocks) > 1}):
            E(f"duplicate anchor @{x}")
        for e in reg.entries_of(d.kind):
            items = entry_items(d, e)
            for it in items:
                if it.get("loose"):
                    W(f"this line in @{e.anchor} doesn't match the entry format \"{e.line}\": {it['line'][:50]}")
            ids = [it["fields"]["id"] for it in items if it["fields"].get("id")]
            for x in sorted({i for i in ids if ids.count(i) > 1}):
                E(f"duplicate entry ID {x}")
        if k.get("code_dir") and d.meta.get("code") and not reg.ledger.enabled \
                and not (reg.root / str(d.meta["code"])).is_dir():
            E(f"code directory doesn't exist: {d.meta['code']}")
        # ---- core-only rules
        if d.kind == "thread" and d.status in ("production", "done"):
            acs = sorted(set(re.findall(r"\bAC-\d+\b", strip_comments(d.section("@spec.ac")))),
                         key=lambda x: int(x[3:]))
            if not acs:
                W("the spec has no numbered acceptance criteria (AC-n)")
            covered = {c for t in tasks_of(pl, d) for c in t.lst("covers")}
            if tasks_of(pl, d) and (missing := [x for x in acs if x not in covered]):
                W(f"acceptance criteria not covered by any task: {', '.join(missing)}")
            if d.status == "done" and (undone := [t.id for t in tasks_of(pl, d)
                                                   if t.status != "done" and thread_of(pl, t) is d
                                                   and not any(x.startswith("BUILD-") for x in t.lst("from"))]):
                E(f"thread closed but still has unfinished tasks: {', '.join(undone)}")
        if d.kind == "task":
            if not thread_of(pl, d) and not task_fbs(pl, d) and d.status != "cancelled":
                E("task has no basis: from needs a finalized thread (THREAD-), or triaged feedback (--from BUILD-x#FB-n; report problems with ./loom report first)")
            th = thread_of(pl, d)
            if th and d.status in ("doing", "review", "done") and th.status in ("sketch", "prototype", "review"):
                E(f"its {th.id} isn't finalized yet ({th.status}); can't start")
    # ---- module hooks
    errors += reg.run_hooks("check", quiet=True)
    # ---- are generated files up to date (real projects only)
    if (reg.root / "loom.toml").is_file() and sync(reg, dry=True):
        warns.append("generated files (AGENTS.md / .claude/ etc.) aren't up to date; run ./loom sync")
    budget = int(reg.module_config(reg.available["core"]).get("agents_md_budget", 0))
    if (reg.root / "loom.toml").is_file() and budget and (n := len(build_agents_md(reg).splitlines())) > budget:
        warns.append(f"AGENTS.md has {n} lines, over the budget of {budget} (every session reads it): trim project/AGENTS.project.md, "
                     "Turn constraints whose trigger moment can be named into rules, or disable modules not in use")
    for w in warns:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{len(pl.docs)} deliverables, {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0
