"""./loom next: who should do what next; next human --json gives the judgment cards waiting on a human."""
from __future__ import annotations

import json

from ..ledger.base import die
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..ledger.todo import next_groups
from ..ledger.judgments import waiting


def cmd_next(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    if a.json:
        if a.who != "human":
            die("--json currently only covers what waits on a human: ./loom next human --json")
        print(json.dumps(waiting(reg, pl), ensure_ascii=False, indent=2))
        return
    if a.who and a.who not in reg.who:
        die(f"unknown {a.who!r}; can be: {' '.join(reg.who)}")
    whos = [a.who] if a.who else list(reg.who)
    shown = False
    for who in whos:
        groups = next_groups(reg, pl, who)
        if not groups:
            continue
        if len(whos) > 1:
            print(f"━━ {reg.who[who]}")
        for g in groups:
            shown = True
            print(f"■ {g.title} ({len(g.items)})")
            print("\n".join(text for _, text in g.items))
    if not shown:
        print("No to-dos" + ("" if pl.docs else ". Start from an idea: per \"An idea\" in ./loom guide (/loom <idea> in Claude Code)"))
