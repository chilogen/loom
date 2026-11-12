"""Record of an order: one role, one ID, one claim.

Each order has a file orders/<ID>.<role>.json at the ledger root, recording the currently valid token; reissuing replaces the token,
An executor holding the old token can no longer post. Tokens only prevent two sessions from accidentally writing the same thing; they aren't secret or tamper-proof.
Writes with LOOM_ORDER=<token> check the token; those without are let through as before — that's how a human's conversation works when it hasn't taken an order.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .base import die
from .registry import Registry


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
