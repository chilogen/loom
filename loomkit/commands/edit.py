"""./loom set / add / resolve: change fields and status, append an entry, resolve an entry."""
from __future__ import annotations

import os

from ..ledger.base import die, today
from ..ledger.document import Doc, format_value, save_doc
from ..ledger.entries import entry_add, entry_items, entry_resolve
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline, parse_kv


def cmd_set(reg: Registry, a):
    proxy = os.environ.get("LOOM_GATE_BY", "").strip()
    reg.ledger.write(lambda: _set(reg, a), f"{a.id} " + " ".join(a.pairs) + (f" (on behalf of {proxy})" if proxy else ""))


def _set(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    updates = dict(parse_kv(x) for x in a.pairs)
    pl.transition(d, updates)
    print(f"{d.id} " + " ".join(f"{k}={format_value(v)}" for k, v in updates.items()))


def cmd_add(reg: Registry, a):
    if not a.entry:
        reg.ledger.refresh()
        d = Pipeline(reg).get(a.id)
        for e in reg.entries_of(d.kind):
            print(f"  {e.name:<10} {e.label or '':<8} @{e.anchor:<16} {e.line}")
        return
    reg.ledger.write(lambda: _add(reg, a), f"{a.id} add {a.entry}")


def _add(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    e = reg.entry(d.kind, a.entry)
    vals = dict(parse_kv(x) for x in a.pairs)
    if "by" in [f for f, _ in e.fields()] and not vals.get("by") and os.environ.get("LOOM_AGENT", "").strip():
        vals["by"] = os.environ["LOOM_AGENT"].strip()      # with an order taken (LOOM_ORDER), this is the order's role
    blocked = pl.get(vals["from"]) if e.blocks and vals.get("from") else None
    if blocked and e.blocks["status"] not in reg.kinds[blocked.kind]["statuses"]:
        die(f"from={blocked.id}: {blocked.kind} has no status {e.blocks['status']}, so it won't be blocked by entries")
    ref, line = entry_add(d, e, vals)
    save_doc(d, {"updated": today()})
    print(f"{d.id}#{ref}  {line}" if e.prefix else f"{d.id} @{e.anchor}  {line}")
    if blocked and blocked.status not in reg.kinds[blocked.kind]["terminal"]:
        pl.transition(blocked, {"status": e.blocks["status"], "blocked_reason": f"waiting on {d.id}#{ref} {vals.get('title', '')}".rstrip()})
        print(f"  ↳ {blocked.id} → {e.blocks['status']}")


def unblock_after(reg: Registry, pl: "Pipeline", d: Doc, entry_id: str):
    """When the resolved entry is a deliverable's last blocker, restore the deliverable to the status the entry declares."""
    for e in reg.entries_of(d.kind):
        if not e.blocks:
            continue
        items = [it for it in entry_items(d, e) if not it.get("loose")]
        hit = next((it for it in items if it["fields"].get("id") == entry_id), None)
        held_id = hit["fields"].get("from") if hit else ""
        if not held_id or held_id not in pl.docs or pl.docs[held_id].status != e.blocks["status"]:
            continue
        if any(it["fields"].get("from") == held_id and not it["fields"].get("done") for it in items):
            continue
        pl.transition(pl.docs[held_id], {"status": e.blocks["restore"], "blocked_reason": ""})
        print(f"  ↳ {held_id} → {e.blocks['restore']} (the entries blocking it are all resolved)")


def cmd_resolve(reg: Registry, a):
    reg.ledger.write(lambda: _resolve(reg, a), f"resolve {a.ref}")


def _resolve(reg: Registry, a):
    doc_id, _, entry_id = a.ref.partition("#")
    if not entry_id:
        die("write it as <ID>#<entry>")
    pl = Pipeline(reg)
    d = pl.get(doc_id)
    route = a.route or ""
    e = next((e for e in reg.entries_of(d.kind) if e.prefix and entry_id.startswith(e.prefix + "-")), None)
    if e and e.human:                             # entries whose destination is decided by humans: need to know who decided
        by = os.environ.get("LOOM_BY_HAND", "").strip() or os.environ.get("LOOM_GATE_BY", "").strip()
        if not by:
            die(f"where this {e.label or 'entry'} goes is a human's judgment: if the human decided in this conversation, "
                f"then LOOM_GATE_BY=<human> ./loom resolve {a.ref} \"{route or '<destination>'}\"; if it isn't decided, stop and ask a human")
        if route and by not in route:
            route = f"{route} ({by})"
    line = entry_resolve(d, entry_id, route, reg)
    save_doc(d, {"updated": today()})
    print(f"{doc_id}#{entry_id}  {line}")
    unblock_after(reg, pl, d, entry_id)
