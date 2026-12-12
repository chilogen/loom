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

from .base import die, git, is_git, today
from .document import Doc, load_doc, parse_blocks, save_doc, split_front
from .entries import Entry, entry_add, entry_items, entry_resolve, template_blocks
from .own_branch import branch_name, exists, owns_branch
from .workspace import located, workspace

if TYPE_CHECKING:
    from .registry import Registry


def record_path(reg: "Registry", id_: str, root: Path | None = None) -> Path:
    return (root or reg.root) / str(reg.setting("work_records")) / f"{id_}.md"


def _own_worktree(reg: "Registry", d: Doc) -> bool:
    """Whether d's work record belongs in d's own git worktree rather than the caller's checkout."""
    return reg.ledger.enabled and is_git(reg.root) and owns_branch(reg, d)


def _write_root(reg: "Registry", d: Doc) -> Path:
    """Workspace root to write d's work record into: d's own worktree (created if active), refusing once finished."""
    if not _own_worktree(reg, d):
        return reg.root
    if d.status in reg.kinds[d.kind]["terminal"] or d.meta.get("merged"):
        die(f"{d.id} is already {d.status} (finished/archived): work-record entries can no longer be written")
    wt, _ = workspace(reg, d)
    return wt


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


def work_doc(reg: "Registry", d: Doc, root: Path | None = None) -> Doc:
    """d's work record; if there is none yet, start one from the work-record sections of the template (not written to disk)."""
    if root is not None:
        p, check_disk = record_path(reg, d.id, root), True
    elif _own_worktree(reg, d):
        wt = located(reg.root, branch_name(d))
        p, check_disk = record_path(reg, d.id, wt), wt is not None
    else:
        p, check_disk = record_path(reg, d.id), True
    if check_disk and p.is_file():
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
    """Where this kind of entry is written: the work record (in d's own worktree when applicable), or the deliverable itself."""
    return work_doc(reg, d, _write_root(reg, d)) if separate(reg, e) else d


def entry_docs(reg: "Registry", d: Doc, e: Entry) -> list[Doc]:
    """Where this kind of entry is read from: the deliverable itself (entries recorded there earlier), plus the work record."""
    if not separate(reg, e):
        return [d]
    w = read_work(reg, d)
    return [d, w] if w else [d]


def _git_work(reg: "Registry", d: Doc, rev: str, p: Path) -> Doc | None:
    rel_path = p.relative_to(reg.root).as_posix()
    r = git("show", f"{rev}:{rel_path}", cwd=reg.root, check=False)
    return load_doc(p, d.kind, r.stdout, owned=reg.owned(d.kind, work=True)) if r.returncode == 0 else None


def read_work(reg: "Registry", d: Doc) -> Doc | None:
    """Read d's work record: in d's own worktree when active; once landed, in its landing commit; else on its branch if any."""
    p = record_path(reg, d.id)
    if _own_worktree(reg, d):
        branch = branch_name(d)
        if wt := located(reg.root, branch):
            wp = record_path(reg, d.id, wt)
            return load_doc(wp, d.kind, owned=reg.owned(d.kind, work=True)) if wp.is_file() else None
        if landed := str(d.meta.get("merged") or "").partition("@")[2]:
            return _git_work(reg, d, landed, p)
        if exists(reg.root, branch):
            return _git_work(reg, d, branch, p)
        return None
    if p.is_file():
        return load_doc(p, d.kind, owned=reg.owned(d.kind, work=True))
    if landed := str(d.meta.get("merged") or "").partition("@")[2]:     # landed: its workspace and branch are gone, the record is in the landing commit
        return _git_work(reg, d, landed, p)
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


def resolve_target(reg: "Registry", d: Doc, entry_id: str) -> Doc:
    """The document holding entry_id for writing: d itself if the entry lives there, else the writable work record."""
    e = next((e for e in reg.entries_of(d.kind) if e.prefix and entry_id.startswith(e.prefix + "-")), None)
    if not e:
        return d
    if any(it["fields"].get("id") == entry_id for it in entry_items(d, e)):
        return d
    return entry_doc(reg, d, e)


def resolve(reg: "Registry", d: Doc, entry_id: str, route: str, append_ids=False) -> str:
    """Resolve an entry (check it, write its destination) in whichever copy it lives in (the deliverable itself or the work record), and write to disk. Returns the changed line."""
    target = resolve_target(reg, d, entry_id)
    line = entry_resolve(target, entry_id, route, reg, append_ids)
    save_entry_doc(reg, d, target)
    return line


def rel(reg: "Registry", p: Path) -> str:
    """Work record path for humans (relative to the executor's workspace)."""
    return os.path.relpath(p, reg.root)
