"""Order: one role, one ID, one claim (./loom order).

Taking an order gets everything needed to start: role description, context, where it may write, model tier, the identity (token) for posting.
Each order has a file orders/<ID>.<role>.json at the ledger root, recording the currently valid token; reissuing replaces the token,
An executor holding the old token can no longer post. Tokens only prevent two sessions from accidentally writing the same thing; they aren't secret or tamper-proof.
Writes with LOOM_ORDER=<token> check the token; those without are let through as before — that's how a human's conversation works when it hasn't taken an order.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import secrets
import sys
import time

from .base import *  # noqa: F401,F403
from .document import Doc
from .registry import Registry
from .pipeline import Pipeline, last_activity, stale_after, idle_text
from .harness import roles, _pick

ORDERS_DIR = "orders"


def short(role: str) -> str:
    return role.removeprefix("loom-")


def order_file(reg: Registry, id_: str, role: str) -> Path:
    return reg.ledger_root / ORDERS_DIR / f"{id_}.{short(role)}.json"


def read_order(reg: Registry, id_: str, role: str) -> dict:
    f = order_file(reg, id_, role)
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def active(order: dict) -> bool:
    """The order is still running: the deliverable's status hasn't changed since it was issued. Once the status changes, all orders on it end (close_orders)."""
    return bool(order) and not order.get("closed")


def close_orders(reg: Registry, id_: str):
    """A deliverable's status changed: all orders on it end and can be issued again right away. Tokens stay — the executor still has to wrap up after handing it over
    (./loom finish after the reviewer sets done); a token lapses only when replaced by a new token or when the claim is taken over."""
    d = reg.ledger_root / ORDERS_DIR
    for f in sorted(d.glob(f"{id_}.*.json")) if d.is_dir() else []:
        o = json.loads(f.read_text(encoding="utf-8"))
        if not o.get("closed"):
            f.write_text(json.dumps(dict(o, closed=True), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def order_of_token(reg: Registry, token: str) -> dict:
    d = reg.ledger_root / ORDERS_DIR
    for f in sorted(d.glob("*.json")) if d.is_dir() else []:
        o = json.loads(f.read_text(encoding="utf-8"))
        if o.get("token") == token:
            return o
    return {}


def check_token(reg: Registry):
    """Before writing the ledger: if an order token is given it must be the currently valid one; when valid, the Agent identity of this write is the order's role."""
    token = os.environ.get("LOOM_ORDER", "").strip()
    if not token:
        return
    o = order_of_token(reg, token)
    if not o:
        die("the order has been taken over: this token (LOOM_ORDER) is no longer valid, and this write wasn't posted. Stop what you're doing and write nothing more; "
            "To continue, take a new order (./loom order <ID> --as <role>)")
    os.environ["LOOM_AGENT"] = o["as"]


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


def context_of(reg: Registry, pl: Pipeline, d: Doc) -> str:
    from .deliverables import task_context
    text = d.path.read_text(encoding="utf-8")
    if d.kind == "task" and (ctx := task_context(reg, pl, d)):
        text += "\n" + ctx
    return text


def issue(reg: Registry, id_: str, as_: str, takeover=False) -> dict:
    """Issue an order (called inside a ledger transaction). Dies if it can't be taken."""
    from .deliverables import _claim
    pl = Pipeline(reg)
    d = pl.get(id_)
    role = _pick(roles(reg), as_, "role", "role")
    name = short(as_)
    old = read_order(reg, id_, name)
    if active(old):                                   # the same order is still in someone else's hands: only a suspected interruption can be taken over
        idle = time.time() - max(last_activity(pl, d), float(old.get("issued", 0)))
        limit = stale_after(reg)
        if not takeover:
            die(f"the order handing {d.id} to {name} has already been taken (activity {idle_text(idle)} ago); add --takeover once you're sure it was interrupted")
        if idle < limit:
            die(f"{d.id}'s order had activity {idle_text(idle)} ago, less than {idle_text(limit)}; can't take over")
    if reg.kinds[d.kind].get("claimable") and d.status in ("todo", "doing"):   # taking an order is claiming
        _claim(reg, argparse.Namespace(id=id_, as_=name, takeover=takeover, force=False, by_order=True))
        d = Pipeline(reg).get(id_)
    token = secrets.token_hex(8)
    f = order_file(reg, id_, name)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"id": d.id, "as": name, "token": token, "issued": time.time()},
                            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "id": d.id, "as": name,
        "role": f"# Role {role.name}\n\n> {role.description}\n\n{role.body.rstrip()}\n",
        "context": context_of(reg, Pipeline(reg), d),
        "writable": writable_of(reg, d),
        "model": model_of(reg, role),
        "token": token,
        "usage": "Posting: prefix every ./loom write command with LOOM_ORDER=<token> (the by of record lines and the commit identity come from this order; no need to pass them)."
                 "If a command reports \"the order has been taken over\", stop and write nothing more. writable is the scope you should write; the deliverable itself changes only through ./loom.",
    }


def cmd_order(reg: Registry, a):
    with contextlib.redirect_stdout(sys.stderr):      # stdout is only the order's JSON; hints from claiming and hooks go to stderr
        order = reg.ledger.write(lambda: issue(reg, a.id, a.as_, a.takeover), f"{a.id} order as {short(a.as_)}")
    print(json.dumps(order, ensure_ascii=False, indent=2))
