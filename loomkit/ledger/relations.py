"""Supersession: human judgments pointing back to completed deliverables."""
from __future__ import annotations

from .base import die
from .branch import judged_by


RELATIONS = ("from", "depends_on", "resolved_by", "supersedes")


def targets(value):
    """Accept a single ID, a comma-separated set, or a frontmatter list."""
    return list(dict.fromkeys(x.strip() for x in (value if isinstance(value, list) else str(value or "").split(",")) if x.strip()))


def supersession_problems(reg, docs, id_, ids):
    out = []
    for target in ids:
        d = docs.get(target)
        if target == id_:
            out.append("a deliverable cannot supersede itself")
        elif d is None:
            out.append(f"supersedes references a nonexistent {target}")
        elif d.status != reg.kinds[d.kind]["done"]:
            out.append(f"supersedes {target}: only a done deliverable can be superseded")
    return out


def check_supersedes(reg, docs, id_, updates, old=None):
    if "supersedes" not in updates:
        return
    ids = targets(updates["supersedes"])
    if ids != targets((old or {}).get("supersedes")) and not judged_by():
        die(f"supersedes is a human's judgment: if the human decided in this conversation, "
            f"LOOM_GATE_BY=<human> ./loom set {id_} supersedes=<ID,…>; otherwise ask a human")
    if problems := supersession_problems(reg, docs, id_, ids):
        die("; ".join(problems))
    updates["supersedes"] = ids


def superseded_by(reg, docs, id_):
    return [d for d in docs.values() if id_ in d.lst("supersedes")
            and d.status == reg.kinds[d.kind]["done"]]
