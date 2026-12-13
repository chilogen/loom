"""Export: deliverable → block tree JSON, kind → schema (for the UI)."""
from __future__ import annotations

import json
import re

from ..ledger.base import loom_version
from ..ledger.document import Doc, strip_comments
from ..ledger.entries import entry_items, template_blocks
from ..ledger.registry import Registry
from ..ledger.relations import RELATIONS
from ..ledger.pipeline import Pipeline
from ..ledger.work import read_work, work_location


# ---------------------------------------------------------------- export
def export_doc(reg: Registry, pl: "Pipeline", d: Doc) -> dict:
    """A deliverable → block tree JSON (UI, board etc. read only this and never parse Markdown themselves).
    work: its work record (how it was made), found the way read_work finds it — this workspace, else the deliverable's branch; null if there is none."""
    links = {k: d.lst(k) for k in RELATIONS if d.lst(k)}
    links["superseded_by"] = [x.id for x in pl.superseded_by(d.id)]
    links["downstream"] = [x.id for x in pl.downstream(d.id)]
    w = read_work(reg, d) if reg.ledger.enabled else None
    return {"id": d.id, "kind": d.kind, "title": d.meta.get("title", ""), "status": d.status,
            "path": pl.rel(d.path), "meta": d.meta, "links": links, "blocks": block_tree(reg, d),
            "work": {"path": work_location(reg, d), "blocks": block_tree(reg, w)} if w else None}


def block_tree(reg: Registry, d: Doc) -> list[dict]:
    """A document's sections as a tree: anchor, title, level, text without comments, table, and the entries read back from it."""
    lines = d.lines
    entries = {e.anchor: e for e in reg.entries_of(d.kind)}
    nodes: dict[int, dict] = {}
    roots: list[dict] = []
    blocks = d.blocks()
    for b in blocks:
        own = b.own(lines)
        node = {"anchor": b.anchor, "title": b.title, "level": b.level,
                "text": strip_comments("\n".join(own)), "blocks": []}
        if (t := parse_table(own)):
            node["table"] = t
        if b.anchor in entries:
            e = entries[b.anchor]
            node["entry"] = e.name
            node["entries"] = [dict(it["fields"], line=it["line"], **({"loose": True} if it.get("loose") else {}))
                               for it in entry_items(d, e, lines)]
        nodes[b.start] = node
        parent = next((p for p in reversed(blocks) if p.start < b.start and p.level < b.level and p.end >= b.end), None)
        (nodes[parent.start]["blocks"] if parent else roots).append(node)
    return roots


def parse_table(own: list[str]) -> dict | None:
    rows = [l.strip() for l in own if l.strip().startswith("|")]
    if len(rows) < 2 or not re.fullmatch(r"\|[\s:|-]+\|", rows[1]):
        return None
    cells = lambda r: [c.strip() for c in r.strip("|").split("|")]  # noqa: E731
    body = [cells(r) for r in rows[2:]]
    return {"header": cells(rows[0]), "rows": [r for r in body if any(r)]}


def export_schema(reg: Registry) -> dict:
    kinds = {}
    for n, k in reg.kinds.items():
        kinds[n] = {
            "prefix": k["prefix"], "id_format": k.get("id_format", "sequence"),
            "module": k["module"].name, "statuses": k["statuses"], "terminal": k["terminal"],
            "gates": [{"id": g["id"], "name": g.get("name", g["id"]), "from": g["from"], "to": g["to"],
                       "fields": g.get("fields", []), "question": g.get("question", "")}
                      for g in reg.gates if g["kind"] == n],
            "blocks": [{"anchor": b.anchor, "title": b.title, "level": b.level, "parent": b.parent}
                       for b in template_blocks(reg, n) if b.anchor],
            "entries": [{"name": e.name, "label": e.label, "anchor": e.anchor, "line": e.line, "prefix": e.prefix,
                         "fields": [f for f, _ in e.fields()], "enums": e.enums, "routed": e.routed, "blocks": e.blocks,
                         "checkbox": e.checkbox, "table": e.table} for e in reg.entries_of(n)],
        }
    return {"loom": loom_version(), "kinds": kinds}


def cmd_export(reg: Registry, a):
    reg.ledger.refresh()
    if a.schema:
        out = export_schema(reg)
    else:
        pl = Pipeline(reg)
        docs = [pl.get(i) for i in a.ids] if a.ids else list(pl.docs.values())
        out = [export_doc(reg, pl, d) for d in docs]
        if len(a.ids) == 1:
            out = out[0]
    print(json.dumps(out, ensure_ascii=False, indent=None if a.compact else 2))
