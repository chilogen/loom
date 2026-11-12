"""./loom board: global board."""
from __future__ import annotations

from ..ledger.base import GENERATED_HEADER, today
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline


def cmd_board(reg: Registry, a):
    if a.write:
        return reg.ledger.write(lambda: board(reg, a), "board")
    reg.ledger.refresh()
    board(reg, a)


def board(reg: Registry, a):
    pl = Pipeline(reg)
    out = [f"# Board\n\n> {GENERATED_HEADER} (loom board --write, {today()})\n"]
    for kind, k in reg.kinds.items():
        docs = pl.of(kind)
        if not docs:
            continue
        summary = " · ".join(f"{s} {n}" for s in k["statuses"] if (n := sum(d.status == s for d in docs)))
        out.append(f"## {k['prefix']} ({k['loop']})  {summary}\n")
        active = [d for d in docs if d.status not in k["terminal"]]
        if active:
            out.append("| ID | Status | Title | Owner |\n|---|---|---|---|")
            out += [f"| {d.id} | {d.status} | {d.meta.get('title', '')} | {d.meta.get('owner', '')} |" for d in active]
            out.append("")
    text = "\n".join(out)
    if a.write:
        p = pl.root / ("README.md" if reg.ledger.enabled else "pipeline/BOARD.md")  # on GitHub the ledger branch's home page is the board
        p.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {pl.rel(p)}")
    else:
        print(text)
