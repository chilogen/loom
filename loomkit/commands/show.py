"""./loom show: a deliverable's overview (what it is and where it stands: front matter, the parts that can be named, chains), or the parts named.

A part is a section of the ledger copy or the work record, or `context` (what modules answer for a taker). Names are resolved as write resolves them,
and each part prints as its stored anchored heading followed by its content verbatim, so reading and writing back round-trips."""
from __future__ import annotations

from dataclasses import dataclass

from ..ledger.base import CONTEXT_ANCHOR, die
from ..ledger.document import ANCHOR_ANYWHERE_RE, Block, Doc, has_content, named
from ..ledger.entries import entry_items, template_blocks
from ..ledger.registry import Registry
from ..ledger.relations import RELATIONS
from ..ledger.pipeline import Pipeline
from ..ledger.orders import active, occupancy_text, read_order
from ..ledger.work import read_work, work_anchors, work_doc, work_location

CONTEXT_HEADING = f"## Context <!-- @{CONTEXT_ANCHOR} -->"


@dataclass
class Part:
    anchor: str
    title: str
    doc: Doc | None          # None: context
    block: Block | None
    where: str               # which document holds it, for humans


def answers(reg: Registry, d: Doc) -> list[tuple[str, str]]:
    """What modules answer at the context moment for d (upstream slices, the entry it was derived from…), as (module, text).
    An answer is content under the context heading: one carrying a section anchor would pass for another part, so it is refused, naming the module."""
    out = reg.ask("context", d)
    for module, text in out:
        if found := ANCHOR_ANYWHERE_RE.findall(text):
            die(f"module {module}'s context answer for {d.id} carries section anchors ({' '.join('@' + x for x in found)}); "
                "anchors mark a deliverable's sections and are the engine's own")
    return out


def parts(reg: Registry, pl: Pipeline, d: Doc) -> tuple[list[Part], list[tuple[str, str]]]:
    """Every part of d that can be named, in order: the ledger copy's sections, the work record's, then context when a module answers."""
    out = [Part(b.anchor, b.title, d, b, "ledger" if reg.ledger.enabled else pl.rel(d.path)) for b in d.blocks()]
    if reg.ledger.enabled:
        w = read_work(reg, d) or work_doc(reg, d)
        where = work_location(reg, d)
        out += [Part(b.anchor, b.title, w, b, where) for b in w.blocks()]
    said = answers(reg, d)
    if said:
        out.append(Part(CONTEXT_ANCHOR, "Context", None, None, "modules " + ", ".join(dict.fromkeys(m for m, _ in said))))
    return out, said


def holds(reg: Registry, p: Part) -> str:
    if p.doc is None:
        return ""
    for e in reg.entries_of(p.doc.kind):
        if e.anchor == p.anchor:
            n = len(entry_items(p.doc, e))
            return "empty" if not n else f"{n} entr{'y' if n == 1 else 'ies'}"
    return "written" if has_content("\n".join(p.block.own(p.doc.lines))) else "empty"


def overview(reg: Registry, pl: Pipeline, d: Doc) -> str:
    ps, _ = parts(reg, pl, d)
    out = [f"# {pl.rel(d.path)}", "", "---", *d.raw_meta_lines, "---", "",
           f"# Parts (read them by name: ./loom show {d.id} <name>…)"]
    wn = max((len(p.anchor) for p in ps), default=0)
    wt = max((len(p.title) for p in ps), default=0)
    wd = max((len(p.where) for p in ps), default=0)
    for p in ps:
        indent = "  " * ((p.block.level - 2) if p.block else 0)
        out.append(f"  {indent}{p.anchor:<{wn}}  {p.title:<{wt}}  {p.where:<{wd}}  {holds(reg, p)}".rstrip())
    out.append("# Chains")
    for key in RELATIONS:
        for u in d.lst(key):
            ud = pl.docs.get(u)
            out.append(f"  ↑ {key:<11} {u} [{ud.status if ud else 'missing'}] {ud.meta.get('title', '') if ud else ''}")
    for dd in pl.superseded_by(d.id):
        out.append(f"  ↓ superseded by {dd.id} [{dd.status}] {dd.meta.get('title', '')}")
    for dd in pl.downstream(d.id):
        out.append(f"  ↓ {dd.kind:<11} {dd.id} [{dd.status}] {dd.meta.get('title', '')}")
    owner = d.meta.get("owner") or ""
    order = read_order(reg, d.id, owner) if owner else {}
    if active(order):
        out += ["", occupancy_text(reg, order)]
    return "\n".join(out) + "\n"


def entry_of(reg: Registry, ps: list[Part], name: str) -> tuple[Part, int] | None:
    """An entry id → (the part holding it, its line)."""
    for p in ps:
        for e in (e for e in reg.entries_of(p.doc.kind) if e.prefix and e.anchor == p.anchor) if p.doc else ():
            for it in entry_items(p.doc, e):
                if it["fields"].get("id") == name:
                    return p, it["row"]
    return None


def named_parts(reg: Registry, pl: Pipeline, d: Doc, names: list[str]) -> str:
    """The parts named, in the order first named, each once: its stored anchored heading, then its content verbatim (or, for entries, their lines).
    An unknown name refuses the whole call before anything is printed: partial output could pass for complete."""
    ps, said = parts(reg, pl, d)
    picked: dict[int, tuple[Part, set | None]] = {}           # id(part) → (part, entry rows; None = whole)
    unknown = []
    for name in names:
        if p := named(ps, name):
            picked[id(p)] = (p, None)
        elif hit := entry_of(reg, ps, name):
            p, row = hit
            rows = picked.setdefault(id(p), (p, set()))[1]
            if rows is not None:
                rows.add(row)
        else:
            unknown.append(name)
    if unknown:
        ids = [it["fields"]["id"] for p in ps if p.doc for e in reg.entries_of(p.doc.kind) if e.prefix and e.anchor == p.anchor
               for it in entry_items(p.doc, e) if it["fields"].get("id")]
        kept_elsewhere = work_anchors(reg, d.kind)
        tblocks = [tb for tb in template_blocks(reg, d.kind)
                   if tb.anchor and tb.anchor not in kept_elsewhere and tb.parent not in kept_elsewhere]
        addable = list(dict.fromkeys(tb.anchor for n in unknown if (tb := named(tblocks, n))))
        hint = ("; missing template section — " + ", ".join(f"./loom write {d.id} {a}" for a in addable) + " adds it"
                if addable else "")
        die(f"{d.id} has no part {' '.join(repr(n) for n in unknown)}; nothing printed. Available sections: {' '.join(p.anchor for p in ps)}; "
            f"or an entry ID{' (' + ' '.join(ids) + ')' if ids else ''}{hint}")
    out = []
    for p, rows in picked.values():
        if p.doc is None:
            text = [CONTEXT_HEADING, *"".join(t.rstrip() + "\n\n" for _, t in said).splitlines()]
        elif rows is None:
            text = p.doc.lines[p.block.start:p.block.end]
        else:
            text = [p.doc.lines[p.block.start]] + [p.doc.lines[r] for r in sorted(rows)]
        while text and not text[-1].strip():
            text.pop()
        out.append("\n".join(text) + "\n")
    return "\n".join(out)


def cmd_show(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    d = pl.get(a.id)
    print(named_parts(reg, pl, d, a.names) if a.names else overview(reg, pl, d), end="")
