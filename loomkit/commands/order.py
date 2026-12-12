"""./loom order: take an order and get everything needed to start — role description, context, where you may write, model tier, the identity (token) used for posting,
and the workspace to continue in (prepared here for kinds that have a branch of their own; the caller's checkout is left alone)."""
from __future__ import annotations

import argparse
import contextlib
import json
import secrets
import socket
import sys
import time

from ..ledger.base import die, is_git
from ..ledger.branch import actor, judged_by, posting_source, replaying, source_of_judgment
from ..ledger.document import Doc
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..ledger.orders import active, idle_seconds, occupancy_text, order_file, public_order, read_order, short
from ..ledger.claim import claim, claimable, idle_text, stale_after
from ..ledger.roles import pick, roles
from ..ledger.own_branch import branch_name, current_branch, owns_branch
from .enter import enter
from .show import CONTEXT_HEADING, answers, overview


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
    """The overview plus computed handoff context a module explicitly supplies for this order."""
    base = overview(reg, Pipeline(reg), d)
    said = answers(reg, d)
    if not said:
        return base
    detail = "".join(text.rstrip() + "\n\n" for _, text in said).rstrip()
    return f"{base}\n{CONTEXT_HEADING}\n{detail}\n"


def takeable(reg: Registry, id_: str, as_: str, takeover=False):
    """Dies if the order can't be taken: the same order is still in someone else's hands, and only a suspected interruption can be taken over. Read-only."""
    pl = Pipeline(reg)
    d = pl.get(id_)
    name = short(as_)
    old = read_order(reg, id_, name)
    if active(old):
        idle = idle_seconds(reg, old)
        limit = stale_after(reg)
        view = occupancy_text(reg, old)
        if not takeover:
            die(f"{view}\nthe order handing {d.id} to {name} has already been taken (activity {idle_text(idle)} ago); add --takeover once you're sure it was interrupted")
        if idle < limit:
            initiated = (old.get("initiated_by") or {}).get("name")
            by = judged_by()
            if not initiated:
                die(f"{view}\n{d.id}'s initiating user is unavailable; can't authorize early takeover")
            if by != initiated:
                die(f"{view}\n{initiated} must authorize early takeover; {d.id}'s order had activity {idle_text(idle)} ago, less than {idle_text(limit)}; can't take over")
            return {"kind": "early forced takeover", "authorized_by": initiated,
                    "source": source_of_judgment(), "displaced": public_order(old)}
        return {"kind": "stale takeover", "quiet_for": idle_text(idle),
                "displaced": public_order(old)}
    return {}


def issue(reg: Registry, id_: str, as_: str, takeover=False, where: dict | None = None) -> dict:
    """Issue an order (called inside a ledger transaction). Dies if it can't be taken."""
    transfer = takeable(reg, id_, as_, takeover)      # checked again here: another order may have been taken since the check before preparing
    d = Pipeline(reg).get(id_)
    role = pick(roles(reg), as_, "role", "role")
    name = short(as_)
    c = reg.kinds[d.kind].get("claim")
    if c and d.status in claimable(c):                # taking an order is claiming
        claim(reg, argparse.Namespace(id=id_, as_=name, takeover=takeover, force=False, by_order=True, transfer=transfer))
        d = Pipeline(reg).get(id_)
    f = order_file(reg, id_, name)
    # Replaying an order taken while offline: the token is the same as before, and the executor holding it keeps writing (ledger/branch.py Ledger._replay)
    replayed = reg.ledger.original(f.relative_to(reg.ledger_root).as_posix())
    original = json.loads(replayed) if replayed else {}
    token = original.get("token") if replayed else secrets.token_hex(8)
    issued = original.get("issued", time.time())
    # Historical orders may lack snapshots; replay preserves their exact absence.
    source = {"issued_from": posting_source()}
    who = actor()
    initiated = {"initiated_by": {"name": who, "source": "ledger-actor"}} if who != "unknown" else {}
    work = {"work": {"branch": (where or {}).get("branch", ""), "machine": socket.gethostname(),
                      "workspace": (where or {}).get("workspace", "")}}
    activity_event = {"at": issued, "kind": "order issued", "scope": "ledger", "source": source["issued_from"]}
    activity = {"activity": {"latest": activity_event, "latest_sourced": activity_event}}
    if replayed:
        source = {"issued_from": original["issued_from"]} if "issued_from" in original else {}
        initiated = {"initiated_by": original["initiated_by"]} if "initiated_by" in original else {}
        work = {"work": original["work"]} if "work" in original else {}
        activity = {"activity": original["activity"]} if "activity" in original else {}
        transfer = {"takeover": original["takeover"]} if "takeover" in original else {}
    else:
        transfer = {"takeover": transfer} if transfer else {}
    record = {"id": d.id, "as": name, "token": token, "issued": issued,
              **source, **initiated, **work, **activity, **transfer}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if transfer.get("takeover"):
        t = transfer["takeover"]
        what = t["kind"]
        if t.get("authorized_by"):
            what += f" authorized by {t['authorized_by']}"
        displaced_session = ((t.get("displaced") or {}).get("issued_from") or {}).get("session")
        if displaced_session:
            what += f"; displaced {displaced_session}"
        reg.ledger.note("order", d.id, what, rank=5)
    return {
        "id": d.id, "as": name,
        "role": f"# Role {role.name}\n\n> {role.description}\n\n{role.body.rstrip()}\n",
        "context": order_context(reg, d),
        "writable": writable_of(reg, d),
        "model": model_of(reg, role),
        "token": token,
        **source, **initiated, **work, **transfer,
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
        order = reg.ledger.write(lambda: issue(reg, a.id, a.as_, a.takeover, where), "order", a.id, f"order {short(a.as_)}")
    # where the work happens: the executor continues there (its harness's cwd, or paths given to its tools), and runs ./loom there too
    print(json.dumps({**order, **where}, ensure_ascii=False, indent=2))
