"""Priority and about: two fields every deliverable can carry, whatever the ledger is about.

Priority: what goes first is a human's judgment, filled only by humans; to-dos sort by it, with unset ones after.
About: which concepts it's about; checking for duplicates before writing something new and finding related ones when taking over both go by it.
"""
from __future__ import annotations

import os
import re

from .base import die
from .document import Doc


PRIORITIES = ("high", "mid", "low")


def priority_number(value) -> int:
    """File name prefix: high/mid/low/unset are 1/2/3/4."""
    p = str(value or "")
    return PRIORITIES.index(p) + 1 if p in PRIORITIES else len(PRIORITIES) + 1


def filename_number(priority="", status="", terminal=()) -> int:
    """Directory order: priority while unfinished; first/later terminal statuses sink to 5/6."""
    if status in terminal:
        return 5 if status == terminal[0] else 6
    return priority_number(priority)


def archived(doc: "Doc", terminal=()) -> bool:
    """Finished and already sunk to the tier its status gives (5-/6-): an archive, settled."""
    if doc.status not in terminal:
        return False
    stem = f"{filename_number(doc.meta.get('priority'), doc.status, terminal)}-{doc.id}"
    return doc.path.stem == stem or doc.path.stem.startswith(stem + "-")


def rank(doc: "Doc | None") -> int:
    """Which tier it ranks in: human-set ones by high, mid, low; unset ones last."""
    return priority_number(doc.meta.get("priority") if doc else "") - 1


def concepts(v) -> list[str]:
    """value of about → list of concepts; separated by commas or 、."""
    items = v if isinstance(v, list) else re.split(r"[,，、]", str(v or ""))
    return [x.strip() for x in items if x and x.strip()]


def about_of(doc: Doc) -> list[str]:
    return concepts(doc.meta.get("about"))


def check_standing(id_: str, updates: dict, old: dict | None = None):
    """Before writing: the priority value must be known and set by a human (by hand, or LOOM_GATE_BY says who); about is normalized into a list."""
    if "about" in updates:
        updates["about"] = concepts(updates["about"])
    if "priority" not in updates or str(updates["priority"]) == str((old or {}).get("priority") or ""):
        return
    p = str(updates["priority"])
    if p and p not in PRIORITIES:
        die(f"priority={p!r} is invalid; valid values: {' '.join(PRIORITIES)} (empty = unset)")
    if not (os.environ.get("LOOM_BY_HAND", "").strip() or os.environ.get("LOOM_GATE_BY", "").strip()):
        die(f"what goes first is a human's judgment: if the human decided in this conversation, LOOM_GATE_BY=<human> ./loom set {id_} priority={p or '<high|mid|low>'}; "
            "If it isn't decided, stop and ask a human")
