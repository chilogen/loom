"""Work record: how it was made (thoughts, changes, results, left undone…).

It's a file in the code tree, one per deliverable (<work_records>/<ID>.md), written in the executor's workspace and travelling with the commits there,
reviewed with the code and merged into main with it (design/two-histories.md "The ledger records only facts others need to see right away").
Whether an entry kind is recorded in the ledger or the work record is declared by the practice in [[entries]] (record = "work"); the engine writes it where the declaration says.
In projects without a ledger, deliverables are in the workspace anyway, and entries are written into the deliverable as before.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

from .base import git, today, worktree_of
from .document import Doc, load_doc, parse_blocks, save_doc, split_front
from .entries import Entry, entry_add, entry_items, entry_resolve, template_blocks

if TYPE_CHECKING:
    from .registry import Registry


def record_path(reg: "Registry", id_: str) -> Path:
    return reg.root / str(reg.setting("work_records")) / f"{id_}.md"


def separate(reg: "Registry", e: Entry) -> bool:
    """This kind of entry is written in the work record (not the deliverable itself): the practice declares it, and the deliverable is in the ledger."""
    return e.work and reg.ledger.enabled


def work_anchors(reg: "Registry", kind: str) -> set[str]:
    """Anchors of the sections this kind keeps in the work record, not in its ledger copy (empty when the project has no ledger)."""
    return {e.anchor for e in reg.entries_of(kind) if separate(reg, e)}


def drop_sections(body: str, anchors: set[str]) -> str:
    """body without the sections (heading through the end of the block) whose anchor is in anchors."""
    if not anchors:
        return body
    lines = body.splitlines()
    gone = set()
    for b in parse_blocks(lines):
        if b.anchor in anchors:
            gone.update(range(b.start, b.end))
    return "".join(l + "\n" for i, l in enumerate(lines) if i not in gone)


def work_doc(reg: "Registry", d: Doc) -> Doc:
    """d's work record (the copy in the executor's workspace); if there is none yet, start one from the work-record sections of the template (not written to disk)."""
    p = record_path(reg, d.id)
    if p.is_file():
        return load_doc(p, d.kind, owned=reg.owned(d.kind, work=True))
    anchors = {e.anchor for e in reg.entries_of(d.kind) if e.work}
    body_lines = split_front(reg.template(d.kind).read_text(encoding="utf-8"))[1].splitlines()
    parts = [f"# {d.id} {d.meta.get('title', '')}: work record", "",
             "<!-- How it was made: travels with the branch, reviewed with the code and merged into main with it. Written only via ./loom add / resolve."
             "The deliverable itself (status, judgments, basis) is in the ledger: ./loom show " + d.id + " -->", ""]
    for b in template_blocks(reg, d.kind):
        if b.anchor in anchors:
            parts += body_lines[b.start:b.own_end]
            if parts[-1].strip():
                parts.append("")
    # entries declared on a kind whose template has no block for them bring their own section, appended when first written (entry_add)
    return Doc(p, d.kind, {"id": d.id, "title": d.meta.get("title", "")}, "\n".join(parts) + "\n",
               [f"id: {d.id}", f"title: {d.meta.get('title', '')}"], reg.owned(d.kind, work=True))


def entry_doc(reg: "Registry", d: Doc, e: Entry) -> Doc:
    """Where this kind of entry is written: the work record, or the deliverable itself."""
    return work_doc(reg, d) if separate(reg, e) else d


def entry_docs(reg: "Registry", d: Doc, e: Entry) -> list[Doc]:
    """Where this kind of entry is read from: the deliverable itself (entries recorded there earlier), plus the work record."""
    if not separate(reg, e):
        return [d]
    w = read_work(reg, d)
    return [d, w] if w else [d]


def read_work(reg: "Registry", d: Doc) -> Doc | None:
    """Read d's work record: the one in this workspace; if none, look on the deliverable's own branch (meta branch) — in a worktree that has it checked out,
    or what's committed on the branch; once landed, in its landing commit. Whoever reviews a task on main can see the approach and evidence on the task branch."""
    p = record_path(reg, d.id)
    if p.is_file():
        return load_doc(p, d.kind, owned=reg.owned(d.kind, work=True))
    rel_path = p.relative_to(reg.root).as_posix()
    if branch := str(d.meta.get("branch") or ""):
        wt = worktree_of(reg.root, branch)
        if wt and (wt / rel_path).is_file():
            return load_doc(wt / rel_path, d.kind, owned=reg.owned(d.kind, work=True))
        r = git("show", f"refs/heads/{branch}:{rel_path}", cwd=reg.root, check=False)
        if r.returncode == 0:
            return load_doc(p, d.kind, r.stdout, owned=reg.owned(d.kind, work=True))
    if landed := str(d.meta.get("merged") or "").partition("@")[2]:     # landed: its workspace and branch are gone, the record is in the landing commit
        r = git("show", f"{landed}:{rel_path}", cwd=reg.root, check=False)
        if r.returncode == 0:
            return load_doc(p, d.kind, r.stdout, owned=reg.owned(d.kind, work=True))
    return None


def save_entry_doc(reg: "Registry", d: Doc, target: Doc):
    """Write to disk after writing an entry: the work record is written out whole; the deliverable itself records its update date (in the ledger)."""
    if target is d:
        save_doc(d, {"updated": today()})
    else:
        target.path.parent.mkdir(parents=True, exist_ok=True)
        save_doc(target, {})


def record(reg: "Registry", d: Doc, name: str, vals: dict) -> tuple[str, str]:
    """Write an entry where it belongs (the deliverable in the ledger, or the work record in the executor's workspace); returns (id, that line)."""
    e = reg.entry(d.kind, name)
    target = entry_doc(reg, d, e)
    ref, line = entry_add(target, e, dict(vals))
    save_entry_doc(reg, d, target)
    return ref, line


def resolve(reg: "Registry", d: Doc, entry_id: str, route: str, append_ids=False) -> str:
    """Resolve an entry (check it, write its destination) in whichever copy it lives in (the deliverable itself or the work record), and write to disk. Returns the changed line."""
    target = d
    e = next((e for e in reg.entries_of(d.kind) if e.prefix and entry_id.startswith(e.prefix + "-")), None)
    if e:
        target = next((x for x in entry_docs(reg, d, e)
                       if any(it["fields"].get("id") == entry_id for it in entry_items(x, e))), entry_doc(reg, d, e))
    line = entry_resolve(target, entry_id, route, reg, append_ids)
    save_entry_doc(reg, d, target)
    return line


def rel(reg: "Registry", p: Path) -> str:
    """Work record path for humans (relative to the executor's workspace)."""
    return os.path.relpath(p, reg.root)
