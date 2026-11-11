"""Judgments waiting on a human (./loom next, ./loom next human --json) and a human posting by hand (judge, called from the ./loom open page).

A judgment card is self-contained: what to judge, the original text of the basis, what each option writes, what happens after choosing.
A card's basis and options are declared by modules in [[gates]] (basis, options); the engine only renders and executes them.
"""
from __future__ import annotations

import json
import os

from .base import *  # noqa: F401,F403
from .document import Doc
from .registry import Registry
from .pipeline import Pipeline, WHO_NAMES, next_groups, outdated

CHANGED = "the basis changed after approval; this approval no longer counts and needs to be judged again"


def basis_text(d: Doc, gate: dict) -> str:
    out = []
    for a in gate.get("basis", []):
        if b := d.block(a.lstrip("@")):
            out.append("\n".join(d.lines[b.start:b.end]).rstrip())
    return "\n\n".join(out)


def card(reg: Registry, d: Doc, gate: dict, changed=False) -> dict:
    name = gate.get("name", gate["id"])
    options = []
    for o in gate.get("options") or [{"name": "pass", "set": {"status": gate["to"][0]}, "then": ""}]:
        sets = dict(o.get("set", {}))
        fills = [f for f, _ in reg.gate_fields(d.kind, sets.get("status", d.status)) if f not in sets]
        options.append({"name": o["name"], "set": sets, "fills": fills, "then": o.get("then", ""),
                        "writes": " ".join([f"{k}={v}" for k, v in sets.items()] + [f"{f}=<your-name>" for f in fills])})
    return {"id": d.id, "gate": gate["id"],
            "what": f"{name}: {gate['question']} — {d.id} {d.meta.get('title', '')}" + (f" ({CHANGED})" if changed else ""),
            "basis": basis_text(d, gate), "options": options}


def cards(reg: Registry, pl: Pipeline) -> list[dict]:
    out = []
    for g in reg.gates:
        out += [card(reg, d, g) for d in pl.of(g["kind"], g["from"])]
        out += [card(reg, d, g, changed=True) for d in pl.of(g["kind"], *g.get("to", [])) if outdated(reg, d) is g]
    return out


def waiting(reg: Registry, pl: Pipeline) -> dict:
    """Everything waiting on a human: judgments are judgment cards that can be settled on the spot; others are the rest waiting on a human (needing a conversation, a playtest)."""
    others = [{"title": g.title, "items": [t.strip() for _, t in g.items]} for g in next_groups(reg, pl, "human")
              if not g.gate]                             # to-dos from gates are already judgment cards; everything else is listed here
    return {"judgments": cards(reg, pl), "others": others}


def cmd_next(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    if a.json:
        if a.who != "human":
            die("--json currently only covers what waits on a human: ./loom next human --json")
        print(json.dumps(waiting(reg, pl), ensure_ascii=False, indent=2))
        return
    whos = [a.who] if a.who else list(WHO_NAMES)
    shown = False
    for who in whos:
        groups = next_groups(reg, pl, who)
        if not groups:
            continue
        if len(whos) > 1:
            print(f"━━ {WHO_NAMES[who]}")
        for g in groups:
            shown = True
            print(f"■ {g.title} ({len(g.items)})")
            print("\n".join(text for _, text in g.items))
    if not shown:
        print("No to-dos" + ("" if pl.docs else ". Start from an idea: per \"An idea\" in ./loom guide (/loom <idea> in Claude Code)"))


def judge(reg: Registry, id_: str, sets: dict) -> str:
    """A human makes a judgment by hand: the gate field gets the human's name, and the ledger records the source as "by hand". Returns what was posted; dies when refused."""
    human = actor()
    os.environ["LOOM_BY_HAND"] = human
    for k in ("LOOM_GATE_BY", "LOOM_ORDER", "LOOM_AGENT"):     # this is the human's own entry, carrying no Agent identity
        os.environ.pop(k, None)
    done: dict = {}

    def fn():
        pl = Pipeline(reg)
        d = pl.get(id_)
        updates = {str(k): str(v) for k, v in sets.items()}
        for f, _ in reg.gate_fields(d.kind, updates.get("status", d.status)):
            updates.setdefault(f, human)
        done.update(updates)
        pl.transition(d, updates)
    told = " ".join(f"{k}={v}" for k, v in sets.items())
    reg.ledger.write(fn, f"{id_} {told} ({human}, by hand)")
    return f"{id_} " + " ".join(f"{k}={v}" for k, v in done.items() if k not in ("updated", "basis_digest"))
