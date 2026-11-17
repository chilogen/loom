"""./loom order: take an order and get everything needed to start — role description, context, where you may write, model tier, the identity (token) used for posting,
and the workspace to continue in (prepared here for kinds that have a branch of their own; the caller's checkout is left alone)."""
from __future__ import annotations

import argparse
import contextlib
import json
import secrets
import sys
import time

from ..ledger.base import die, is_git
from ..ledger.branch import posting_source, replaying
from ..ledger.document import Doc
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..ledger.orders import active, order_file, read_order, short
from ..ledger.claim import claim, claimable, idle_text, last_activity, stale_after
from ..ledger.roles import pick, roles
from ..ledger.own_branch import branch_name, current_branch, owns_branch
from .enter import enter
from .show import overview


def role_config(reg: Registry, role: str) -> dict:
    """This role's config in loom.toml: both [roles.reviewer] and [roles.loom-reviewer] are accepted, the short name wins."""
    cfg = reg.config.get("roles", {})
    return {**cfg.get(f"loom-{short(role)}", {}), **cfg.get(short(role), {})}


def model_of(reg: Registry, role) -> str:
    """Model tier: model in loom.toml [roles.<role>] wins, otherwise the default declared by the role file."""
    return str(role_config(reg, role.name).get("model") or role.model)


def writable_of(reg: Registry, d: Doc) -> list[str]:
    """Where it may write: the paths a module's [[writable]] declares for this kind of deliverable. Declared only, not enforced."""
    out = []
    for w in reg.writable:
        if w["kind"] == d.kind:
            vals = dict(reg.module_config(reg.available[w["module"]]), id=d.id, stem=d.path.stem)
            out += [p.format_map(vals) for p in w.get("paths", [])]
    return out


def order_context(reg: Registry, d: Doc) -> str:
    """The same overview ./loom show <ID> gives: the taker names the parts it needs next."""
    return overview(reg, Pipeline(reg), d)


def takeable(reg: Registry, id_: str, as_: str, takeover=False):
    """Dies if the order can't be taken: the same order is still in someone else's hands, and only a suspected interruption can be taken over. Read-only."""
    pl = Pipeline(reg)
    d = pl.get(id_)
    name = short(as_)
    old = read_order(reg, id_, name)
    if active(old):
        idle = time.time() - max(last_activity(pl, d), float(old.get("issued", 0)))
        limit = stale_after(reg)
        if not takeover:
            die(f"the order handing {d.id} to {name} has already been taken (activity {idle_text(idle)} ago); add --takeover once you're sure it was interrupted")
        if idle < limit:
            die(f"{d.id}'s order had activity {idle_text(idle)} ago, less than {idle_text(limit)}; can't take over")


def issue(reg: Registry, id_: str, as_: str, takeover=False) -> dict:
    """Issue an order (called inside a ledger transaction). Dies if it can't be taken."""
    takeable(reg, id_, as_, takeover)                 # checked again here: another order may have been taken since the check before preparing
    d = Pipeline(reg).get(id_)
    role = pick(roles(reg), as_, "role", "role")
    name = short(as_)
    c = reg.kinds[d.kind].get("claim")
    if c and d.status in claimable(c):                # taking an order is claiming
        claim(reg, argparse.Namespace(id=id_, as_=name, takeover=takeover, force=False, by_order=True))
        d = Pipeline(reg).get(id_)
    f = order_file(reg, id_, name)
    # Replaying an order taken while offline: the token is the same as before, and the executor holding it keeps writing (ledger/branch.py Ledger._replay)
    replayed = reg.ledger.original(f.relative_to(reg.ledger_root).as_posix())
    original = json.loads(replayed) if replayed else {}
    token = original.get("token") if replayed else secrets.token_hex(8)
    # Historical orders may lack the snapshot; replay preserves that absence too.
    source = {"issued_from": posting_source()}
    if replayed:
        source = {"issued_from": original["issued_from"]} if "issued_from" in original else {}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"id": d.id, "as": name, "token": token,
                             "issued": original.get("issued", time.time()), **source},
                            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "id": d.id, "as": name,
        "role": f"# Role {role.name}\n\n> {role.description}\n\n{role.body.rstrip()}\n",
        "context": order_context(reg, d),
        "writable": writable_of(reg, d),
        "model": model_of(reg, role),
        "token": token,
        **source,
        "usage": "Posting: prefix every ./loom write command with LOOM_ORDER=<token> (the by of record lines and the commit identity come from this order; no need to pass them)."
                 "If a command reports \"the order has been taken over\", stop and write nothing more. writable is the scope you should write; the deliverable itself changes only through ./loom. "
                 "workspace is where this work lives: continue there (files, commits and every ./loom command), not in the directory the order was taken from.",
    }


def cmd_order(reg: Registry, a):
    where = {"workspace": str(reg.root), "branch": current_branch(reg.root) if is_git(reg.root) else ""}
    with contextlib.redirect_stdout(sys.stderr):      # stdout is only the order's JSON; hints from entering, claiming and hooks go to stderr
        if not replaying() and is_git(reg.root):       # its work happens in its own workspace: prepare that first; a refused preparation claims nothing
            reg.ledger.refresh()
            takeable(reg, a.id, a.as_, a.takeover)     # a refused order touches no workspace either
            if owns_branch(reg, d := Pipeline(reg).get(a.id)):
                where = {"workspace": str(enter(reg, d)), "branch": branch_name(d)}
        order = reg.ledger.write(lambda: issue(reg, a.id, a.as_, a.takeover), "order", a.id, f"order {short(a.as_)}")
    # where the work happens: the executor continues there (its harness's cwd, or paths given to its tools), and runs ./loom there too
    print(json.dumps({**order, **where}, ensure_ascii=False, indent=2))
