"""Gate basis: an approval only holds for the version that was seen at the time."""
from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

from .document import Doc, has_content
from .registry import Registry

if TYPE_CHECKING:
    from .pipeline import Pipeline


def basis_digest(doc: Doc, gate: dict) -> str:
    """Digest of the current content of the gate's basis ([[gates]] basis anchors)."""
    text = "\n".join(l.rstrip() for a in gate["basis"] for l in doc.section(a).splitlines() if l.strip())
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def digest_key(gate: dict) -> str:
    """Which front matter field records the digest of the basis this gate saw at the time: a kind of deliverable can have more than one gate, each recorded separately."""
    return f"basis_{gate['id']}"


def filled(doc: Doc, gate: dict) -> bool:
    """The human has filled all this gate's fields: the judgment has been made."""
    return all(doc.meta.get(f) for f in gate.get("fields", []))


def outdated(reg: Registry, doc: Doc) -> list[dict]:
    """The basis changed after a human judged: return every stale gate. Computed, not written into status; deliverables without a digest don't count.
    Judgments are made at two kinds of moments: passing a gate into to; or, still in from, only filling in the gate fields (when one status transition has two gates, they're confirmed one by one)."""
    stale = []
    for g in reg.gates:
        seen = str(doc.meta.get(digest_key(g)) or "")
        if seen and g["kind"] == doc.kind and g.get("basis") and seen != basis_digest(doc, g) \
                and (doc.status in g.get("to", []) or (doc.status == g["from"] and filled(doc, g))):
            stale.append(g)
    return stale


def waiting_for(pl: "Pipeline", gate: dict) -> list[Doc]:
    """Deliverables waiting on a human for this judgment: in the from status, gate fields not all filled, basis already written."""
    return [d for d in pl.of(gate["kind"], gate["from"]) if not filled(d, gate)
            and (not gate.get("basis") or any(has_content(d.section(a)) for a in gate["basis"]))]


def judged_again(pl: "Pipeline", gate: dict) -> list[Doc]:
    """Deliverables whose basis changed after a human judged them, waiting to be judged again."""
    return [d for d in pl.of(gate["kind"]) if gate in outdated(pl.reg, d)]


def held(pl: "Pipeline") -> set[str]:
    """Deliverables that must not move forward: those whose approval has expired, and those that have them in their basis (from)."""
    out = {d.id for d in pl.docs.values() if outdated(pl.reg, d)}
    grew = bool(out)
    while grew:
        more = {d.id for d in pl.docs.values() if d.id not in out and out & set(d.lst("from"))}
        out, grew = out | more, bool(more)
    return out
