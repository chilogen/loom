"""Gate basis: an approval only holds for the version that was seen at the time."""
from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

from .document import Doc
from .registry import Registry

if TYPE_CHECKING:
    from .pipeline import Pipeline


def basis_digest(doc: Doc, gate: dict) -> str:
    """Digest of the current content of the gate's basis ([[gates]] basis anchors)."""
    text = "\n".join(l.rstrip() for a in gate["basis"] for l in doc.section(a).splitlines() if l.strip())
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def outdated(reg: Registry, doc: Doc) -> "dict | None":
    """The basis changed after approval: return that gate. Computed, not written into status; deliverables without a digest don't count."""
    seen = str(doc.meta.get("basis_digest") or "")
    for g in reg.gates:
        if seen and g["kind"] == doc.kind and g.get("basis") and doc.status in g.get("to", []) \
                and seen != basis_digest(doc, g):
            return g
    return None


def held(pl: "Pipeline") -> set[str]:
    """Deliverables that must not move forward: those whose approval has expired, and those that have them in their basis (from)."""
    out = {d.id for d in pl.docs.values() if outdated(pl.reg, d)}
    grew = bool(out)
    while grew:
        more = {d.id for d in pl.docs.values() if d.id not in out and out & set(d.lst("from"))}
        out, grew = out | more, bool(more)
    return out
