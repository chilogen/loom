"""Record of an order: one role, one ID, one claim.

Each order has a file orders/<ID>.<role>.json at the ledger root, recording the currently valid token; reissuing replaces the token,
An executor holding the old token can no longer post. Tokens only prevent two sessions from accidentally writing the same thing; they aren't secret or tamper-proof.
Writes with LOOM_ORDER=<token> check the token; those without are let through as before — that's how a human's conversation works when it hasn't taken an order.
"""
from __future__ import annotations

import json
import os
import socket
import time
from pathlib import Path

from .base import die, git
from .branch import posting_source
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
    (landing after its status moved); a token lapses only when replaced by a new token or when the claim is taken over."""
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


def _source_text(source: dict) -> str:
    harness = source.get("harness") or "unknown"
    return harness + (f", session={source['session']}" if source.get("session") else "")


def _stored_activity(order: dict) -> tuple[dict, dict]:
    """The latest and latest sourced observations stored with an order, with a historical-order fallback."""
    activity = order.get("activity") or {}
    latest = dict(activity.get("latest") or {})
    sourced = dict(activity.get("latest_sourced") or {})
    if not latest and order.get("issued"):
        latest = {"at": float(order["issued"]), "kind": "order issued"}
        if order.get("issued_from"):
            latest["source"] = order["issued_from"]
            sourced = dict(latest)
    return latest, sourced


def observed_activity(reg: Registry, order: dict) -> tuple[dict, dict]:
    """Latest observable work and latest source-carrying work. Git/worktree observations never borrow a session."""
    latest, sourced = _stored_activity(order)
    work = order.get("work") or {}
    branch = work.get("branch") or ""
    if branch:
        r = git("log", "-1", "--format=%ct", branch, cwd=reg.root, check=False)
        if r.returncode == 0 and r.stdout.strip():
            at = float(r.stdout.strip())
            # Git commit times have one-second precision while issued/activity
            # observations may carry fractions. A commit in the same second is
            # the later, more concrete branch event.
            if at >= int(float(latest.get("at", 0))) and at >= int(float(order.get("issued", 0))):
                latest = {"at": at, "kind": "branch commit", "scope": "git"}
    workspace = work.get("workspace") or ""
    if workspace and work.get("machine") == socket.gethostname() and Path(workspace).is_dir():
        status = git("status", "--porcelain", "-z", cwd=Path(workspace), check=False)
        if status.returncode == 0 and status.stdout:
            mtimes = []
            for item in status.stdout.split("\0"):
                path = item[3:] if len(item) > 3 else ""
                p = Path(workspace) / path
                if p.exists():
                    mtimes.append(p.stat().st_mtime)
            at = max(mtimes, default=time.time())
            if at >= float(latest.get("at", 0)):
                latest = {"at": at, "kind": "workspace change", "scope": "local workspace"}
    return latest, sourced


def idle_seconds(reg: Registry, order: dict) -> float:
    latest, _ = observed_activity(reg, order)
    return max(0.0, time.time() - float(latest.get("at", order.get("issued", 0))))


def public_order(order: dict) -> dict:
    """The auditable occupancy fields, excluding the posting token."""
    # A transfer's displaced snapshot describes the occupancy it replaced; it
    # does not recursively embed the whole chain of earlier transfer audits.
    return {k: v for k, v in order.items() if k not in ("token", "takeover")}


def occupancy_text(reg: Registry, order: dict) -> str:
    """Human view of qualified evidence about an active order. Never claims liveness or displays the token."""
    from .claim import idle_text

    latest, sourced = observed_activity(reg, order)
    source = order.get("issued_from") or {}
    initiated = order.get("initiated_by") or {}
    work = order.get("work") or {}
    lines = [
        "# Active order occupancy",
        f"  role: {order.get('as', 'unknown')}",
        f"  issuing source: {_source_text(source) if source else 'unavailable'}",
        (f"  initiating user: {initiated.get('name')} ({str(initiated.get('source', '')).replace('-', ' ')})"
         if initiated.get("name") else "  initiating user: unavailable"),
    ]
    if latest:
        lines.append(f"  latest activity: {latest.get('kind', 'observed activity')}")
        lines.append(f"    source: {_source_text(latest['source'])}" if latest.get("source") else "    source unavailable")
    if sourced:
        lines.append(f"  latest sourced activity: {sourced.get('kind', 'observed activity')}; {_source_text(sourced.get('source') or {})}")
    if work:
        facts = [f"branch={work['branch']}"] if work.get("branch") else []
        facts += [f"machine={work['machine']}"] if work.get("machine") else []
        facts += [f"workspace={work['workspace']}"] if work.get("workspace") else []
        lines.append("  work location: " + ("; ".join(facts) if facts else "unavailable"))
    else:
        lines.append("  work location: unavailable")
    lines += [f"  idle: {idle_text(idle_seconds(reg, order))}",
              "  qualification: these are locators and observations, not a verified current holder"]
    return "\n".join(lines)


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
    # A valid token ties this write to the occupant. Store the source supplied by
    # this write; later Git/worktree observations remain deliberately unsourced.
    source = posting_source()
    now = time.time()
    event = {"at": now, "kind": "ledger write", "scope": "ledger", "source": source}
    o["activity"] = {"latest": event, "latest_sourced": event}
    order_file(reg, o["id"], o["as"]).write_text(
        json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
