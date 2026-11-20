"""Judgments waiting on a human: judgment cards (what to judge, the original text of the basis, what each option writes, what happens after choosing), and a human making a judgment by hand."""
from __future__ import annotations

import os

from .branch import actor
from .document import Doc
from .registry import Registry
from .gates import judged_again, waiting_for
from .pipeline import Pipeline
from .todo import next_groups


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
        fills = []
        if "status" in sets:
            fills = [f for f, _ in reg.gate_fields(d.kind, sets["status"], d.status) if f not in sets]
        fills += [k for k, v in sets.items() if v == ""]          # fields written as empty values: fill in the name of the person judging
        options.append({"name": o["name"], "set": sets, "fills": fills, "then": o.get("then", ""),
                        "writes": " ".join([f"{k}={v}" for k, v in sets.items() if v != ""] + [f"{f}=<your-name>" for f in fills])})
    return {"id": d.id, "gate": gate["id"],
            "what": f"{name}: {gate['question']} — {d.id} {d.meta.get('title', '')}" + (f" ({CHANGED})" if changed else ""),
            "basis": basis_text(d, gate), "options": options}


def cards(reg: Registry, pl: Pipeline) -> list[dict]:
    out = []
    for g in reg.gates:
        out += [card(reg, d, g) for d in waiting_for(pl, g)]
        out += [card(reg, d, g, changed=True) for d in judged_again(pl, g)]
    return out


def waiting(reg: Registry, pl: Pipeline) -> dict:
    """Everything waiting on a human: judgments are judgment cards that can be settled on the spot; others are the rest waiting on a human (needing a conversation, a playtest)."""
    others = [{"title": g.title, "items": [t.strip() for _, t in g.items]} for g in next_groups(reg, pl, "human")
              if not g.gate]                             # to-dos from gates are already judgment cards; everything else is listed here
    return {"judgments": cards(reg, pl), "others": others}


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
        updates = {str(k): str(v) or human for k, v in sets.items()}      # fields written as empty values in the option: fill in the person judging
        if "status" in updates:
            for f, _ in reg.gate_fields(d.kind, updates["status"], d.status):
                updates.setdefault(f, human)
        done.update(updates)
        # A judgment made by hand on the page replays as this set carrying LOOM_BY_HAND (Loom-Source: by-hand restores it)
        reg.ledger.command = {"argv": ["set", id_, *(f"{k}={v}" for k, v in updates.items())]}
        pl.transition(d, updates)
    reg.ledger.write(fn)                                       # gates and status are recorded by transition; provenance by-hand goes into the trailers
    return f"{id_} " + " ".join(f"{k}={v}" for k, v in done.items() if k != "updated" and not k.startswith("basis_"))
