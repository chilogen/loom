"""./loom board: global board."""
from __future__ import annotations

from ..ledger.base import GENERATED_HEADER, today
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline


def cmd_board(reg: Registry, a):
    if a.write:
        return reg.ledger.write(lambda: board(reg, a), "board", what="board")
    reg.ledger.refresh()
    board(reg, a)


def board_data(reg: Registry) -> dict:
    """The board as data (the one source for ./loom board and the page): every kind with its statuses and counts, every deliverable."""
    pl = Pipeline(reg)
    kinds = []
    for kind, k in reg.kinds.items():
        docs = pl.of(kind)
        kinds.append({
            "kind": kind, "prefix": k["prefix"], "loop": k["loop"], "statuses": k["statuses"], "terminal": k["terminal"],
            "counts": {s: n for s in k["statuses"] if (n := sum(d.status == s for d in docs))},
            "deliverables": [{"id": d.id, "kind": kind, "status": d.status, "title": d.meta.get("title", ""),
                              "owner": d.meta.get("owner", ""), "priority": d.meta.get("priority", "")} for d in docs]})
    return {"kinds": kinds}


def board(reg: Registry, a):
    data = board_data(reg)
    out = [f"# Board\n\n> {GENERATED_HEADER} (loom board --write, {today()})\n"]
    for k in data["kinds"]:
        docs = k["deliverables"]
        if not docs:
            continue
        summary = " · ".join(f"{s} {n}" for s, n in k["counts"].items())
        out.append(f"## {k['prefix']} ({k['loop']})  {summary}\n")
        active = [d for d in docs if d["status"] not in k["terminal"]]
        if active:
            out.append("| ID | Status | Title | Owner |\n|---|---|---|---|")
            out += [f"| {d['id']} | {d['status']} | {d['title']} | {d['owner']} |" for d in active]
            out.append("")
    text = "\n".join(out)
    if a.write:
        pl = Pipeline(reg)
        p = pl.root / ("BOARD.md" if reg.ledger.enabled else "pipeline/BOARD.md")
        p.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {pl.rel(p)}")
    else:
        print(text)
