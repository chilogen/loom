"""Deliverable set: loading, chains, entry conditions and status transitions."""
from __future__ import annotations

import os
import re
from pathlib import Path

from .base import die, today
from .document import Doc, has_content, load_doc, parse_value, save_doc
from .entries import template_blocks
from .registry import Registry
from .gates import basis_digest
from .orders import close_orders


class Pipeline:
    def __init__(self, reg: Registry):
        self.reg = reg
        self.root = reg.ledger_root     # where deliverables live (ledger or workspace)
        self.work = reg.root            # code workspace
        self.docs: dict[str, Doc] = {}
        self.bad: list[tuple[Path, str]] = []
        for kind, k in reg.kinds.items():
            d = self.root / k["dir"]
            if not d.is_dir():
                continue
            for p in sorted(d.glob(f"{k['prefix']}-*.md")):
                doc = load_doc(p, kind)
                if not doc.meta:
                    self.bad.append((p, "missing frontmatter"))
                elif doc.id in self.docs:
                    self.bad.append((p, f"duplicate ID: {doc.id}"))
                else:
                    self.docs[doc.id] = doc

    def get(self, id_: str) -> Doc:
        if id_ not in self.docs:
            die(f"{id_} not found")
        return self.docs[id_]

    def of(self, kind: str, *statuses: str) -> list[Doc]:
        return [d for d in self.docs.values() if d.kind == kind and (not statuses or d.status in statuses)]

    def downstream(self, id_: str) -> list[Doc]:
        return [d for d in self.docs.values()
                if id_ in d.lst("from") or id_ in d.lst("depends_on") or id_ in d.lst("resolved_by")]

    def next_id(self, kind: str) -> str:
        k = self.reg.kinds[kind]
        n = 0
        d = self.root / k["dir"]
        if d.is_dir():
            for p in d.glob(f"{k['prefix']}-*"):
                m = re.match(rf"{k['prefix']}-(\d{{4}})", p.name)
                if m:
                    n = max(n, int(m.group(1)))
        return f"{k['prefix']}-{n + 1:04d}"

    def rel(self, p: Path) -> str:
        return os.path.relpath(p, self.work)

    def pending_deps(self, d: Doc) -> list[str]:
        return [x for x in d.lst("depends_on")
                if x not in self.docs or self.docs[x].status != self.reg.kinds[self.docs[x].kind]["done"]]

    def parts(self, d: Doc) -> list[Doc]:
        """Deliverables composing d: when its kind declares parts (which kinds compose it), those in from that still count."""
        kind = self.reg.kinds[d.kind].get("parts")
        if not kind or kind not in self.reg.kinds:
            return []
        k = self.reg.kinds[kind]
        return [x for x in self.docs.values() if x.kind == kind and d.id in x.lst("from")
                and (x.status == k["done"] or x.status not in k["terminal"])]

    def entry_problems(self, doc: Doc, status: str) -> list[str]:
        """Declarable conditions for entering status (required fields, human gate fields, required sections, open questions cleared).
        Conditions to compute are answered by modules' <kind>:<status> hooks (run in transition)."""
        k = self.reg.kinds[doc.kind]
        out = [f"needs field {f}" for f in k["required"].get(status, []) if not doc.meta.get(f)]
        out += [f"{g}: a human must fill in {f} (with the human's explicit authorization: LOOM_GATE_BY=<human> ./loom set {doc.id} {f}=<human> …)"
                for f, g in self.reg.gate_fields(doc.kind, status) if not doc.meta.get(f)]
        out += [f"needs '## {self.title_of(doc.kind, s)}' written first" for s in k["required_sections"].get(status, [])
                if not has_content(doc.section(s))]
        if status in k["no_open_questions"] and doc.open_questions():
            out.append(f"{len(doc.open_questions())} open questions still unanswered")
        return out

    def title_of(self, kind: str, name: str) -> str:
        """"@spec" → the heading in the template ("Spec"), for hints; returned unchanged if not an anchor."""
        if not name.startswith("@"):
            return name
        return next((b.title for b in template_blocks(self.reg, kind) if b.anchor == name[1:]), name)

    def transition(self, doc: Doc, updates: dict):
        """Change fields; if the status changes, check entry conditions and run the <kind>:<status> hook; refuse if anything fails, listing everything at once."""
        new_status = updates.get("status")
        changed = new_status is not None and new_status != doc.status
        updates["updated"] = today()
        if new_status is not None and new_status != doc.status:
            if new_status not in self.reg.kinds[doc.kind]["statuses"]:
                die(f"valid statuses of {doc.kind}: {' '.join(self.reg.kinds[doc.kind]['statuses'])}")
            # Write the other fields first so checks and hooks see the full proposed state; on refusal only the status stays unchanged
            save_doc(doc, {k: v for k, v in updates.items() if k != "status"})
            problems = ["  - " + p for p in self.entry_problems(doc, new_status)]      # declarable conditions
            problems += ["  " + f for f in self.reg.run_hooks(f"{doc.kind}:{new_status}", doc)]   # what needs computing: modules answer
            if problems:
                die(f"{doc.id} → {new_status} refused (other fields saved):\n" + "\n".join(problems))
        target = new_status if new_status is not None else doc.status
        for g in self.reg.gates:                         # passing a gate: record the digest of the basis seen then; the approval only holds for this version
            if g["kind"] == doc.kind and g.get("basis") and target in g.get("to", []) \
                    and (target != doc.status or any(f in updates for f in g.get("fields", []))):
                updates["basis_digest"] = basis_digest(doc, g)
        save_doc(doc, updates)
        if changed:                                      # status changed: all orders on this deliverable end
            close_orders(self.reg, doc.id)


def parse_kv(s: str):
    if "=" not in s:
        die(f"arguments should be key=value: {s}")
    k, v = s.split("=", 1)
    return k.strip(), parse_value(v)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]
