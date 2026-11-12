"""./loom about: find deliverables by concept; with no concept, list the concepts in use."""
from __future__ import annotations

from ..ledger.pipeline import Pipeline
from ..ledger.registry import Registry
from ..ledger.standing import about_of
from ..ledger.todo import fmt


def related(pl: Pipeline, concept: str) -> list:
    return [d for d in pl.docs.values() if concept in about_of(d)]


def cmd_about(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    if a.concept:
        docs = related(pl, a.concept)
        print("\n".join(fmt(d) for d in docs) if docs else f"no deliverable is about \"{a.concept}\" (./loom about lists the concepts in use)")
        return
    count: dict[str, int] = {}
    for d in pl.docs.values():
        for c in about_of(d):
            count[c] = count.get(c, 0) + 1
    if not count:
        print("No deliverable states what it's about yet (./loom set <ID> about=<concept>,<concept>)")
    for c, n in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {c}  {n}")
