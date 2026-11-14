"""./loom set / add / resolve / write: change fields and status, append entries, resolve an entry, write a whole section of free text."""
from __future__ import annotations

import os
import sys

from ..ledger.base import die, today
from ..ledger.document import Doc, format_value, save_doc
from ..ledger.entries import entry_add, entry_items
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline, parse_kv
from ..ledger.merge import due, land, precheck
from ..ledger.own_branch import archive, merge_rule
from ..ledger.work import entry_doc, entry_docs, resolve, save_entry_doc


def cmd_set(reg: Registry, a):
    status = dict(parse_kv(x) for x in a.pairs).get("status")
    reg.ledger.refresh()
    before = Pipeline(reg).get(a.id)
    branch, into = due(reg, before, status) if status and status != before.status else ("", "")
    if branch:                                       # this step merges: go ahead only if it merges cleanly (design/two-histories.md)
        precheck(reg, before, status)
    reg.ledger.write(lambda: _set(reg, a))           # what was done (fields, status, gates) is recorded by transition
    if branch:                                       # status posted: squash into one commit on main, and the ledger records it
        sha = land(reg, Pipeline(reg).get(a.id), branch, into)
        reg.ledger.write(lambda: _merged(reg, a.id, f"{into}@{sha[:12]}"), event="merge", id_=a.id, what="merge", Commit=sha)
    elif status and status != before.status and status in reg.kinds[before.kind]["terminal"] \
            and status != merge_rule(reg, before).get("at"):
        archive(reg, Pipeline(reg).get(a.id))        # ended without merging: its own branch is kept out of sight


def _merged(reg: Registry, id_: str, where: str):
    pl = Pipeline(reg)
    pl.transition(pl.get(id_), {"merged": where})
    print(f"{id_} merged={where}")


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
    reg.ledger.write(lambda: _add(reg, a))


def entry_values(pairs: list[str]) -> list[dict]:
    """k=v pairs → the values of one or more entries: a key given several times makes several entries; other keys are shared (add said text=… text=…)."""
    shared: dict = {}
    many: dict[str, list] = {}
    for k, v in (parse_kv(x) for x in pairs):
        many.setdefault(k, []).append(v)
    n = max((len(v) for v in many.values()), default=1)
    for k, vs in many.items():
        if len(vs) == 1:
            shared[k] = vs[0]
        elif len(vs) != n:
            die(f"when writing several entries, repeated keys must be given the same number of times: {k} was given {len(vs)} times, others {n} times")
    return [dict(shared, **{k: vs[i] for k, vs in many.items() if len(vs) > 1}) for i in range(n)]


def _add(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    e = reg.entry(d.kind, a.entry)
    rows = entry_values(a.pairs)
    reg.ledger.note("entry", d.id, f"add {e.name}", rank=3, Entry=e.name, Count=len(rows) if len(rows) > 1 else "")
    for vals in rows:
        if "by" in [f for f, _ in e.fields()] and not vals.get("by") and os.environ.get("LOOM_AGENT", "").strip():
            vals["by"] = os.environ["LOOM_AGENT"].strip()      # with an order taken (LOOM_ORDER), this is the order's role
        blocked = pl.get(vals["from"]) if e.blocks and vals.get("from") else None
        if blocked and e.blocks["status"] not in reg.kinds[blocked.kind]["statuses"]:
            die(f"from={blocked.id}: {blocked.kind} has no status {e.blocks['status']}, so it won't be blocked by entries")
        target = entry_doc(reg, d, e)               # the deliverable in the ledger, or the work record in the executor's workspace (declared by the practice)
        ref, line = entry_add(target, e, vals)
        save_entry_doc(reg, d, target)
        print(f"{d.id}#{ref}  {line}" if e.prefix else f"{d.id} @{e.anchor}  {line}")
        if blocked and blocked.status not in reg.kinds[blocked.kind]["terminal"]:
            pl.transition(blocked, {"status": e.blocks["status"], "blocked_reason": f"waiting on {d.id}#{ref} {vals.get('title', '')}".rstrip()})
            print(f"  ↳ {blocked.id} → {e.blocks['status']}")


def unblock_after(reg: Registry, pl: "Pipeline", d: Doc, entry_id: str):
    """When the resolved entry is a deliverable's last blocker, restore the deliverable to the status the entry declares."""
    for e in reg.entries_of(d.kind):
        if not e.blocks:
            continue
        items = [it for x in entry_docs(reg, d, e) for it in entry_items(x, e) if not it.get("loose")]
        hit = next((it for it in items if it["fields"].get("id") == entry_id), None)
        held_id = hit["fields"].get("from") if hit else ""
        if not held_id or held_id not in pl.docs or pl.docs[held_id].status != e.blocks["status"]:
            continue
        if any(it["fields"].get("from") == held_id and not it["fields"].get("done") for it in items):
            continue
        pl.transition(pl.docs[held_id], {"status": e.blocks["restore"], "blocked_reason": ""})
        print(f"  ↳ {held_id} → {e.blocks['restore']} (the entries blocking it are all resolved)")


def cmd_resolve(reg: Registry, a):
    reg.ledger.write(lambda: _resolve(reg, a))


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
    reg.ledger.note("entry", d.id, f"resolve {entry_id}", rank=3, Entry=e.name if e else "")
    line = resolve(reg, d, entry_id, route)
    print(f"{doc_id}#{entry_id}  {line}")
    unblock_after(reg, pl, d, entry_id)


def cmd_write(reg: Registry, a):
    text = sys.stdin.read()
    if reg.ledger.command:
        reg.ledger.command["stdin"] = text      # the content comes from stdin: record it too, and give it again on replay
    reg.ledger.write(lambda: _write(reg, a, text))


def _write(reg: Registry, a, text: str):
    """Replace a whole section of free text (design, scenarios, body) with the given content; the section name may be an anchor or a heading. The explanatory comment at the start of the section is kept."""
    pl = Pipeline(reg)
    d = pl.get(a.id)
    name = a.section.lstrip("@")
    b = next((b for b in d.blocks() if b.anchor == name), None) or next((b for b in d.blocks() if b.title == name), None)
    if not b or not b.anchor:
        avail = " ".join(f"{b.anchor} ({b.title})" for b in d.blocks() if b.anchor and b.level == 2)
        die(f"{d.id} has no section {a.section!r}; available: {avail}")
    lines = d.lines
    own = lines[b.start + 1:b.end]                   # the whole section, subsections included
    keep, in_comment = [], False                      # the explanatory comment at the start of a section (<!-- … -->)
    for l in own:
        s = l.strip()
        if in_comment or s.startswith("<!--"):
            keep.append(l)
            in_comment = "-->" not in s
            continue
        break
    new = keep + text.rstrip("\n").splitlines() + [""]
    d.body = "".join(l + "\n" for l in lines[:b.start + 1] + new + lines[b.end:])
    reg.ledger.note("section", d.id, f"write {b.anchor}", rank=3, Section=b.anchor)
    save_doc(d, {"updated": today()})
    print(f"{d.id} @{b.anchor}  wrote {len(text.splitlines())} lines")
