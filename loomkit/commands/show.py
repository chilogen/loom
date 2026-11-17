"""./loom show: a deliverable, one of its blocks or entries, plus whatever the modules think its next handler needs to see."""
from __future__ import annotations

from ..ledger.base import die
from ..ledger.document import Doc
from ..ledger.entries import entry_items
from ..ledger.registry import Registry
from ..ledger.relations import RELATIONS
from ..ledger.pipeline import Pipeline
from ..ledger.work import entry_docs, read_work, rel


def context_of(reg: Registry, d: Doc) -> str:
    """What someone taking over this deliverable needs to see besides the deliverable itself: modules answer at the context moment (upstream slices, the entry it was derived from…)."""
    return "\n".join(t.rstrip() + "\n" for t in reg.ask("context", d))


def cmd_show(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    doc_id, _, part = a.id.partition("#")
    d = pl.get(doc_id)
    if part:
        print(show_part(reg, d, part))
        return
    print(f"# {pl.rel(d.path)}\n")
    print(d.path.read_text(encoding="utf-8"))
    if reg.ledger.enabled and (w := read_work(reg, d)):      # work record: this workspace's copy, else its branch's, else the one it landed with
        print(f"# Work record {rel(reg, w.path)}\n")
        print("---\n" + "\n".join(w.raw_meta_lines) + "\n---\n" + w.body if w.raw_meta_lines else w.body)
    if ctx := context_of(reg, d):
        print(ctx)
    print("# Chains")
    for key in RELATIONS:
        for u in d.lst(key):
            ud = pl.docs.get(u)
            print(f"  ↑ {key:<11} {u} [{ud.status if ud else 'missing'}] {ud.meta.get('title', '') if ud else ''}")
    for dd in pl.superseded_by(d.id):
        print(f"  ↓ superseded by {dd.id} [{dd.status}] {dd.meta.get('title', '')}")
    for dd in pl.downstream(d.id):
        print(f"  ↓ {dd.kind:<11} {dd.id} [{dd.status}] {dd.meta.get('title', '')}")


def show_part(reg: Registry, d: Doc, part: str) -> str:
    """ID#anchor → that block (with sub-blocks); ID#entry-id → that line."""
    lines = d.lines
    if b := d.block(part.lstrip("@")):
        return "\n".join(lines[b.start:b.end]).rstrip() + "\n"
    for e in reg.entries_of(d.kind):
        for it in (it for x in entry_docs(reg, d, e) for it in entry_items(x, e)):
            if it["fields"].get("id") == part:
                return it["line"].strip()
    anchors = " ".join(f"#{b.anchor}" for b in d.blocks() if b.anchor and b.level == 2)
    die(f"{d.id} has no #{part}. Available sections: {anchors}; or an entry ID")
