"""To-dos: who should do what next (./loom next, the driver, and the human's page all take it from here).

There are only three sources: gates (waiting on a human judgment), [[inbox]] declared by modules (some kind of deliverable in some statuses),
computed by modules' code at the next moment. The engine itself adds only one group: open questions not yet answered.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from .base import die
from .document import Doc
from .registry import Registry
from .gates import held, judged_again, waiting_for
from .pipeline import Pipeline
from .standing import rank


@dataclass
class Todo:
    """A group of to-dos. items are (deliverable ID, one line for humans); role is the role it should go to (short name; empty = not an Agent's job)."""
    title: str
    items: list
    role: str = ""
    takeover: bool = False        # this group is claims suspected interrupted: take over when dispatching orders
    gate: str = ""                # which gate this group comes from (gate ID): each of its items has a judgment card


def row(d: Doc, extra: str = "") -> tuple[str, str]:
    return d.id, fmt(d, extra)


def fmt(d: Doc, extra: str = "") -> str:
    owner = f" @{d.meta['owner']}" if d.meta.get("owner") else ""
    first = f" ‹{d.meta['priority']}›" if d.meta.get("priority") else ""
    return f"  {d.id:<13} [{d.status}]{first} {d.meta.get('title', '')}{owner}{('  — ' + extra) if extra else ''}"


def asked_groups(reg: Registry, pl: Pipeline, who: str) -> list[Todo]:
    """To-dos computed by modules. The stdout of the next hook is a JSON array, each item
    {"who", "title", "items": [[ID, one line for humans], …], "role" (optional), "takeover" (optional)}; ask everything at once, taken by who."""
    if not hasattr(pl, "_asked"):
        pl._asked = []
        for text in reg.ask("next"):
            try:
                pl._asked += json.loads(text)
            except json.JSONDecodeError as e:
                die(f"the next hook's output isn't JSON: {e}")
    return [Todo(g["title"], [tuple(i) for i in g.get("items", [])], g.get("role", ""), bool(g.get("takeover")))
            for g in pl._asked if g.get("who") == who]


def next_groups(reg: Registry, pl: Pipeline, who: str) -> list[Todo]:
    groups: list[Todo] = []
    if who == "human":
        for g in reg.gates:
            groups.append(Todo(f"{g.get('name', g['id'])}: {g['question']}", [row(d) for d in waiting_for(pl, g)], gate=g["id"]))
            groups.append(Todo(f"{g.get('name', g['id'])}: the basis changed after approval, waiting for you to approve again (an approval only holds for the version seen at the time)",
                               [row(d) for d in judged_again(pl, g)], gate=g["id"]))
    for i in reg.inbox:
        if i["who"] == who and i["kind"] in reg.kinds:
            extra = i.get("show", "")
            groups.append(Todo(i["title"], [row(d, str(d.meta.get(extra, "")) if extra else "")
                                            for d in pl.of(i["kind"], *i.get("statuses", []))
                                            if not (i.get("unclaimed") and d.meta.get("owner"))], i.get("role", "")))
    groups += asked_groups(reg, pl, who)
    if who == "human":
        qs = [(d.id, f"  {d.id:<13} {q}") for d in pl.docs.values()
              if d.status not in reg.kinds[d.kind]["terminal"] for q in d.open_questions()]
        groups.append(Todo("Open questions", qs))
    else:                                    # deliverables with expired approvals and those derived from them don't move forward until a human approves again
        stop = held(pl)
        for g in groups:
            g.items = [it for it in g.items if it[0] not in stop]
    for g in groups:                         # what goes first is set by humans: within each group sort by priority, unset ones after, same tier keeps the original order
        g.items = sorted(g.items, key=lambda it: rank(pl.docs.get(it[0])))
    return [g for g in groups if g.items]
