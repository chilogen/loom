"""Deliverable set: loading, chains, entry conditions and status transitions."""
from __future__ import annotations

import os
import re
import uuid
from pathlib import Path

from .base import die, today
from .branch import judged_by
from .document import Doc, has_content, load_doc, parse_value, save_doc
from .entries import entry_items, template_blocks
from .registry import Registry
from .gates import basis_digest, digest_key
from .orders import close_orders
from .standing import check_standing, filename_number
from .relations import check_supersedes, superseded_by
from .work import entry_docs


UUID_RE = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def id_pattern(prefix: str, id_format: str = "sequence") -> str:
    suffix = UUID_RE if id_format == "uuid" else r"\d+"
    return rf"{re.escape(prefix)}-{suffix}"


def artifact_stem(id_: str, slug: str, priority="", status="", terminal=()) -> str:
    """Deliverable file names: priority sorts to-dos; the kind's terminal statuses sink."""
    stable = f"{id_}-{slug}" if slug else id_
    return f"{filename_number(priority, status, terminal)}-{stable}"


def artifact_slug(doc: Doc) -> str:
    """Keep an explicit --slug from the existing file name; both the old format and the priority-prefixed format are readable."""
    _, found, tail = doc.path.stem.partition(doc.id)
    return tail.lstrip("-") if found else slugify(str(doc.meta.get("title", "")))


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
            pat = id_pattern(k["prefix"], k.get("id_format", "sequence"))
            for p in sorted(d.glob("*.md")):
                if not re.search(rf"(?:^|-){pat}(?:$|-)", p.stem):
                    continue
                doc = load_doc(p, kind, owned=reg.owned(kind))
                if not doc.meta:
                    self.bad.append((p, "missing frontmatter"))
                elif not doc.id.startswith(k["prefix"] + "-"):
                    self.bad.append((p, f"ID should start with {k['prefix']}-"))
                elif doc.id in self.docs:
                    self.bad.append((p, f"duplicate ID: {doc.id}"))
                else:
                    self.docs[doc.id] = doc

    def get(self, id_: str) -> Doc:
        if id_ not in self.docs:
            die(f"no {id_} ({id_} not found)")
        return self.docs[id_]

    def of(self, kind: str, *statuses: str) -> list[Doc]:
        return [d for d in self.docs.values() if d.kind == kind and (not statuses or d.status in statuses)]

    def downstream(self, id_: str) -> list[Doc]:
        return [d for d in self.docs.values()
                if id_ in d.lst("from") or id_ in d.lst("depends_on") or id_ in d.lst("resolved_by")]

    def superseded_by(self, id_: str) -> list[Doc]:
        return superseded_by(self.reg, self.docs, id_)

    def next_id(self, kind: str) -> str:
        k = self.reg.kinds[kind]
        if k.get("id_format") == "uuid":
            while True:
                candidate = f"{k['prefix']}-{uuid.uuid4()}"
                if candidate not in self.docs:
                    return candidate
        n = 0
        for doc in self.of(kind):
            m = re.fullmatch(rf"{re.escape(k['prefix'])}-(\d+)", doc.id)
            if m:
                n = max(n, int(m.group(1)))
        return f"{k['prefix']}-{n + 1}"            # no zero-padding: REQ-18, not REQ-0018

    def rel(self, p: Path) -> str:
        """Path for humans: a deliverable in the ledger points to its copy in the .ledger/ snapshot (the private checkout commands read and write isn't shown to humans)."""
        led = self.reg.ledger
        if led.enabled and Path(p).is_relative_to(led.path):
            p = led.snapshot / Path(p).relative_to(led.path)
        return os.path.relpath(p, self.work)

    def sync_filename(self, doc: Doc):
        """Sync the numeric prefix after priority or status changes."""
        target = doc.path.with_name(
            artifact_stem(doc.id, artifact_slug(doc), doc.meta.get("priority"), doc.status,
                          self.reg.kinds[doc.kind]["terminal"]) + ".md"
        )
        if target == doc.path:
            return
        if target.exists():
            die(f"can't rename {self.rel(doc.path)} to {self.rel(target)}: the target already exists")
        doc.path.rename(target)
        doc.path = target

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
                for f, g in self.reg.gate_fields(doc.kind, status, doc.status) if not doc.meta.get(f)]
        out += [f"needs '## {self.title_of(doc.kind, s)}' written first" for s in k["required_sections"].get(status, [])
                if not any(has_content(x.section(s)) for x in self.section_docs(doc, s))]
        if status in k["no_open_questions"] and doc.open_questions():
            out.append(f"{len(doc.open_questions())} open questions still unanswered")
        if status in k["terminal"] and (loose := self.loose_ends(doc)):      # done only with no loose ends
            out.append(f"there are still unresolved entries: {', '.join(loose)}. Resolve them (./loom resolve {doc.id}#<entry>), "
                       f"or write a destination — another deliverable (./loom resolve {doc.id}#<entry> \"<ID>\")")
        return out

    def section_docs(self, doc: Doc, anchor: str) -> list[Doc]:
        """Where a section's content lives: the deliverable itself; if the section is written by work-record entries, the work record too."""
        e = next((e for e in self.reg.entries_of(doc.kind) if "@" + e.anchor == anchor), None)
        return entry_docs(self.reg, doc, e) if e else [doc]

    def loose_ends(self, doc: Doc) -> list[str]:
        """Unresolved entries: checkable ones not checked, ones with a destination without it written (with both, either one counts as resolved)."""
        return [it["fields"].get("id") or it["line"][:24]
                for e in self.reg.entries_of(doc.kind) if e.checkbox or e.routed
                for x in entry_docs(self.reg, doc, e) for it in entry_items(x, e)
                if not it.get("loose") and not it["fields"].get("done") and not it["fields"].get("route")]

    def title_of(self, kind: str, name: str) -> str:
        """"@spec" → the heading in the template ("Spec"), for hints; returned unchanged if not an anchor."""
        if not name.startswith("@"):
            return name
        return next((b.title for b in template_blocks(self.reg, kind) if b.anchor == name[1:]), name)

    def gates_of(self, doc: Doc) -> list[dict]:
        """Gates with a basis on this kind of deliverable."""
        return [g for g in self.reg.gates if g["kind"] == doc.kind and g.get("basis")]

    @staticmethod
    def judged_now(gate: dict, updates: dict) -> bool:
        """A human made this gate's judgment in this write: filled its fields."""
        return any(f in updates for f in gate.get("fields", []))

    def refusals(self, doc: Doc, status: str, updates: dict | None = None) -> list[str]:
        """Why doc can't enter status right now, by what can be declared: entry conditions, a gate skipped, and judgments whose basis changed since.
        A gate guards the moment work starts: its after statuses are entered only from its to (or after) statuses, never around it."""
        updates = updates or {}
        through = [g for g in self.reg.gates if g["kind"] == doc.kind and status in g.get("after", [])]
        skipped = sorted({t for g in through if doc.status not in g.get("to", []) + g.get("after", []) for t in g.get("to", [])})
        return ["  - " + p for p in self.entry_problems(doc, status)] + (
            [f"  - {status} is entered only through {' or '.join(skipped)} (./loom set {doc.id} status={skipped[0]} first)"] if skipped else []) + [
            f"  - {g.get('name', g['id'])}: the basis changed after the judgment, waiting for a human to judge again (./loom next human)"
            for g in self.gates_of(doc) if status in g.get("to", []) + g.get("after", []) and not self.judged_now(g, updates)
            and doc.meta.get(digest_key(g)) and doc.meta[digest_key(g)] != basis_digest(doc, g)]

    def check_fixed(self, doc: Doc, updates: dict):
        """A kind's fixed declaration: from the named status on (that status and those after it), the listed fields keep the value they had."""
        k = self.reg.kinds[doc.kind]
        if doc.status not in k["statuses"]:
            return
        reached = k["statuses"].index(doc.status)
        for status, fields in k["fixed"].items():
            if status not in k["statuses"] or k["statuses"].index(status) > reached:
                continue
            for f in fields:
                if f in updates and str(updates[f] or "") != str(doc.meta.get(f) or ""):
                    die(f"{doc.id}'s {f} is fixed from {status} on ({f}: {doc.meta.get(f) or '(empty)'}); "
                        f"what it records can't change. If it should be another, make a new {doc.kind}")

    def transition(self, doc: Doc, updates: dict, hooks=True, propose=False):
        """Change fields; if the status changes, check entry conditions (fields, sections, gates: all listed at once), and only when they hold
        run the <kind>:<status> hooks, stopping at the first refusal: cheap checks first, so a missing section doesn't wait on a full verification run.
        A completion (commands/edit.py) splits this in three so that a long acceptance never holds the ledger: propose=True saves the other fields and
        checks the entry conditions without entering the status; the hooks then run outside any ledger transaction; hooks=False enters without running them again."""
        check_standing(doc.id, updates, doc.meta)
        for f, allowed in self.reg.kinds[doc.kind]["enums"].items():     # the values a kind declares for a field: a typo is refused, not stored
            if updates.get(f) and str(updates[f]) not in allowed:
                die(f"{f}={updates[f]!r} is invalid; valid values: {' '.join(allowed)}")
        self.check_fixed(doc, updates)
        check_supersedes(self.reg, self.docs, doc.id, updates, doc.meta)
        if (theirs := sorted(f for f in updates if f in self.reg.human_fields and updates[f])) and not judged_by():
            die(f"{', '.join(theirs)} is only filled by a human. If the human decided in this conversation, "
                f"LOOM_GATE_BY=<human> ./loom set {doc.id} " + " ".join(f"{f}=<human>" for f in theirs) +
                "; if it isn't decided, stop and ask a human (./loom next human)")
        new_status = updates.get("status")
        old_status = doc.status
        changed = new_status is not None and new_status != doc.status
        fields = [k for k in updates if k != "status"]
        if changed and not propose:                      # a ledger commit can say what it did: status, fields (gates below)
            self.reg.ledger.note("status", doc.id, f"status {old_status} -> {new_status}", rank=2,
                                 Status=f"{old_status} -> {new_status}")
        elif fields:
            self.reg.ledger.note("field", doc.id, "set " + ",".join(fields), rank=1, Field=",".join(fields))
        updates["updated"] = today()
        if new_status is not None and new_status != doc.status:
            if new_status not in self.reg.kinds[doc.kind]["statuses"]:
                die(f"valid statuses of {doc.kind}: {' '.join(self.reg.kinds[doc.kind]['statuses'])}")
            # Write the other fields first so checks and hooks see the full proposed state; on refusal only the status stays unchanged
            save_doc(doc, {k: v for k, v in updates.items() if k != "status"})
            self.sync_filename(doc)
            problems = self.refusals(doc, new_status, updates)                         # declarable conditions
            if not problems and hooks and not propose:      # transition conditions and hooks are ordered prerequisites
                problems += ["  " + f for f in self.reg.run_hooks(f"{doc.kind}:{new_status}", doc, stop_on_failure=True)]
            if problems:
                die(f"{doc.id} → {new_status} refused (other fields saved):\n" + "\n".join(problems))
            fresh = load_doc(doc.path, doc.kind)         # hooks may write into this deliverable (evidence produced by a program): carry on from what it wrote
            doc.meta, doc.body, doc.raw_meta_lines = fresh.meta, fresh.body, fresh.raw_meta_lines
            if propose:                                  # conditions hold: the status itself is entered later
                updates = {k: v for k, v in updates.items() if k != "status"}
                new_status, changed = None, False
        target = new_status if new_status is not None else doc.status
        for g in self.gates_of(doc):                     # a human made this judgment: record the digest of the basis seen then; the judgment only holds for this version
            if self.judged_now(g, updates) and target in [g["from"], *g.get("to", [])] \
                    or changed and target in g.get("to", []) and not doc.meta.get(digest_key(g)):
                updates[digest_key(g)] = basis_digest(doc, g)
        for g in self.reg.gates:                         # a human judgment is recorded as a gate event: which gate, its basis at the time
            if g["kind"] == doc.kind and self.judged_now(g, updates):
                self.reg.ledger.note("gate", doc.id, f"gate {g['id']}", rank=4, Gate=g["id"],
                                     Basis=updates.get(digest_key(g), ""))
        save_doc(doc, updates)
        self.sync_filename(doc)
        if changed:                                      # status changed: all orders on this deliverable end
            close_orders(self.reg, doc.id)


def parse_kv(s: str):
    if "=" not in s:
        die(f"arguments should be key=value: {s}")
    k, v = s.split("=", 1)
    return k.strip(), parse_value(v)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]
