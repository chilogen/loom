"""./loom set / add / resolve / write: change fields and status, append entries, resolve an entry, write a whole section of free text."""
from __future__ import annotations

import argparse
import os
import sys

from ..ledger.base import die, git, is_git, today
from ..ledger.document import ANCHOR_ANYWHERE_RE, Doc, format_value, named, save_doc, split_front
from ..ledger.entries import entry_add, entry_items, entry_resolve, template_blocks
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline, parse_kv
from ..ledger.merge import due, land, precheck
from ..ledger.orders import check_token
from ..ledger.own_branch import archive, merge_rule
from ..ledger.workspace import completing, retire
from ..ledger.work import entry_doc, entry_docs, resolve_target, save_entry_doc, separate, work_anchors


def cmd_set(reg: Registry, a):
    status = dict(parse_kv(x) for x in a.pairs).get("status")
    reg.ledger.refresh()
    before = Pipeline(reg).get(a.id)
    entering = status and status != before.status
    if entering and status == merge_rule(reg, before).get("at") and is_git(reg.root):
        return _complete(reg, a, status)
    reg.ledger.write(lambda: _set(reg, a))           # what was done (fields, status, gates) is recorded by transition
    if entering and status in reg.kinds[before.kind]["terminal"]:
        archive(reg, Pipeline(reg).get(a.id))        # ended without merging: its own branch is kept out of sight


def _complete(reg: Registry, a, status: str):
    """Entering the status that merges: one completion at a time, across all workspaces, checks, accepts, lands and registers (ledger/workspace.py completing).
    The ledger's write lock is held only for the short postings, never through acceptance: others keep posting progress and taking orders meanwhile."""
    with completing(reg.root):
        reg.ledger.refresh()                         # whoever completed before us may have moved main and the ledger: check against what is there now
        d = Pipeline(reg).get(a.id)
        branch, into = due(reg, d, status)
        precheck(reg, d, status)
        reg.ledger.write(lambda: _set(reg, a, propose=True))     # other fields saved, entry conditions and judgments checked
        d = Pipeline(reg).get(a.id)
        tip = git("rev-parse", branch, cwd=reg.root).stdout if branch else ""
        if failures := reg.run_hooks(f"{d.kind}:{status}", d, stop_on_failure=True):       # acceptance: long, outside the ledger
            die(f"{d.id} → {status} refused (other fields saved):\n" + "\n".join("  " + f for f in failures))
        if branch:
            if git("rev-parse", branch, cwd=reg.root).stdout != tip:
                die(f"{d.id} → {status} refused: {branch} changed while it was being accepted, so what passed isn't what would land. Run it again")
            precheck(reg, d, status)
        reg.ledger.refresh()
        check_token(reg)
        pl = Pipeline(reg)
        d = pl.get(a.id)
        if problems := pl.refusals(d, status):                        # conditions and judgments still hold after acceptance: only then land
            die(f"{d.id} → {status} refused:\n" + "\n".join(problems))
        sha = land(reg, d, branch, into) if branch else ""
        reg.ledger.write(lambda: _set(reg, argparse.Namespace(id=a.id, pairs=[f"status={status}"]), hooks=False))
        if sha:                                      # landed and registered: the ledger records the commit on main
            reg.ledger.write(lambda: _merged(reg, a.id, f"{into}@{sha[:12]}"), event="merge", id_=a.id, what="merge", Commit=sha)
        if branch:                                   # landed: its workspace ends with it, when nothing there would be lost
            retire(reg.root, reg.root)


def _merged(reg: Registry, id_: str, where: str):
    pl = Pipeline(reg)
    pl.transition(pl.get(id_), {"merged": where})
    print(f"{id_} merged={where}")


def _set(reg: Registry, a, **how):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    updates = dict(parse_kv(x) for x in a.pairs)
    pl.transition(d, updates, **how)
    shown = {k: v for k, v in updates.items() if not (how.get("propose") and k in ("status", "updated"))}
    if shown:
        print(f"{d.id} " + " ".join(f"{k}={format_value(v)}" for k, v in shown.items()))


def cmd_add(reg: Registry, a):
    if not a.entry:
        reg.ledger.refresh()
        d = Pipeline(reg).get(a.id)
        for e in reg.entries_of(d.kind):
            print(f"  {e.name:<10} {e.label or '':<8} @{e.anchor:<16} {e.line}")
        return
    if reg.ledger.enabled:
        d = Pipeline(reg).get(a.id)
        e = reg.entry(d.kind, a.entry)
        if separate(reg, e) and not e.blocks:
            (reg.ledger.before_write or (lambda: None))()
            return _add(reg, a)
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
        target = entry_doc(reg, d, e)               # the deliverable in the ledger, or refs/loom/work/<ID> (declared by the practice)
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
    doc_id, _, entry_id = a.ref.partition("#")
    if reg.ledger.enabled and entry_id:
        d = Pipeline(reg).get(doc_id)
        e = next((e for e in reg.entries_of(d.kind) if e.prefix and entry_id.startswith(e.prefix + "-")), None)
        if e and separate(reg, e) and not any(it["fields"].get("id") == entry_id for it in entry_items(d, e)) and not any(x.blocks for x in reg.entries_of(d.kind)):
            (reg.ledger.before_write or (lambda: None))()
            return _resolve(reg, a)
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
    target = resolve_target(reg, d, entry_id)
    line = entry_resolve(target, entry_id, route, reg)
    save_entry_doc(reg, d, target)
    print(f"{doc_id}#{entry_id}  {line}")
    unblock_after(reg, pl, d, entry_id)


def cmd_write(reg: Registry, a):
    text = sys.stdin.read()
    if reg.ledger.command:
        reg.ledger.command["stdin"] = text      # the content comes from stdin: record it too, and give it again on replay
    reg.ledger.write(lambda: _write(reg, a, text))


def _leading_comment(lines: list[str]) -> list[str]:
    """The first comment (<!-- … -->, possibly several lines) at the very start of lines; [] if they don't start with one."""
    if not lines or not lines[0].strip().startswith("<!--"):
        return []
    for i, l in enumerate(lines):
        if "-->" in l:
            return lines[:i + 1]
    return list(lines)


def _insert_from_template(reg: Registry, d: Doc, name: str) -> bool:
    """A deliverable written before its template gained a section (an upgrade added it): put that section in, with its template heading and
    leading comment, at its template place — before the next template section the deliverable has, else after the previous one. False if the template has no such section."""
    tlines = split_front(reg.template(d.kind).read_text(encoding="utf-8"))[1].splitlines()
    tblocks = [tb for tb in template_blocks(reg, d.kind) if tb.anchor]
    tb = named(tblocks, name)
    if not tb or tb.anchor in work_anchors(reg, d.kind):
        return False
    have = {b.anchor: b for b in d.blocks() if b.anchor}
    peers = [x for x in tblocks if x.level == tb.level and x.parent == tb.parent]
    i = peers.index(tb)
    lines = d.lines
    at = next((have[x.anchor].start for x in peers[i + 1:] if x.anchor in have), None)
    if at is None:
        at = next((have[x.anchor].end for x in reversed(peers[:i]) if x.anchor in have), len(lines))
    head = [tlines[tb.start], *_leading_comment(tlines[tb.start + 1:tb.end])]
    pre = [""] if at and lines[at - 1].strip() else []
    d.body = "".join(l + "\n" for l in lines[:at] + pre + head + [""] + lines[at:])
    return True


def _write(reg: Registry, a, text: str):
    """Replace a whole section of free text (design, scenarios, body) with the given content; the section name may be an anchor or a heading, and only the deliverable's own sections can be named.
    The text stays entirely in that section: headings in it are its body, and text carrying a section anchor (<!-- @x -->, the engine's own syntax) is refused.
    The explanatory comment at the start of the section is kept, once: if the text starts with it, as a section read back from ./loom show does, that copy isn't added again.
    A section the template has but this older deliverable lacks is added first, at its template place."""
    pl = Pipeline(reg)
    d = pl.get(a.id)
    if anchors := list(dict.fromkeys(ANCHOR_ANYWHERE_RE.findall(text))):
        die(f"{d.id}: nothing written: the text carries section anchors ({' '.join('@' + x for x in anchors)}); anchors mark a deliverable's sections and are the engine's own. "
            f"Write only the content of {a.section!r}, without them")
    b = d.named(a.section)
    if not b and _insert_from_template(reg, d, a.section):
        b = d.named(a.section)
    if not b:
        avail = " ".join(f"{b.anchor} ({b.title})" for b in d.blocks() if b.anchor and b.level == 2)
        die(f"{d.id} has no section {a.section!r}; available: {avail}")
    lines = d.lines
    keep = _leading_comment(lines[b.start + 1:b.end])  # the section's explanatory comment (<!-- … -->), stored once
    given = text.rstrip("\n").splitlines()
    while keep and [l.strip() for l in _leading_comment(given)] == [l.strip() for l in keep]:
        given = given[len(keep):]                     # the text starts with it, as ./loom show printed the section: it isn't written twice
    new = keep + given + [""]
    d.body = "".join(l + "\n" for l in lines[:b.start + 1] + new + lines[b.end:])
    reg.ledger.note("section", d.id, f"write {b.anchor}", rank=3, Section=b.anchor)
    save_doc(d, {"updated": today()})
    print(f"{d.id} @{b.anchor}  wrote {len(text.splitlines())} lines")
