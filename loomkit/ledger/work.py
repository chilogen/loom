"""Work record: how it was made (thoughts, changes, results, left undone…).

While a deliverable is active, its work record lives in a per-deliverable git ref refs/loom/work/<ID> (outside refs/heads/ and refs/loom/ledger),
so work-record writes never dirty the code worktree and never contend with the shared ledger.
When the deliverable lands on main, merge.py materializes it into <work_records>/<ID>.md in the squash commit on main and deletes the ref
(design/two-histories.md). On drop, own_branch.archive moves it to refs/loom/archive/work/<ID>.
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
from .workspace import located
from .work_ref import (
    archive_ref,
    archive_work_ref,
    delete_ref,
    fetch_work_ref,
    read_ref,
    ref_head,
    restore_ref,
    sync_work_refs,
    work_ref,
    write_ref,
)

if TYPE_CHECKING:
    from .registry import Registry


def record_path(reg: "Registry", id_: str, root: Path | None = None) -> Path:
    return (root or reg.root) / str(reg.setting("work_records")) / f"{id_}.md"


def record_rel(reg: "Registry", id_: str) -> str:
    return f"{str(reg.setting('work_records')).strip('/')}/{id_}.md"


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


def _is_finished(reg: "Registry", d: Doc) -> bool:
    return d.status in reg.kinds[d.kind]["terminal"] or bool(d.meta.get("merged"))


def _require_writable(reg: "Registry", d: Doc):
    if _is_finished(reg, d):
        die(f"{d.id} is already {d.status} (finished/archived): work-record entries can no longer be written")


def _git_work(reg: "Registry", d: Doc, rev: str, p: Path) -> Doc | None:
    r = git("show", f"{rev}:{record_rel(reg, d.id)}", cwd=reg.root, check=False)
    return load_doc(p, d.kind, r.stdout, owned=reg.owned(d.kind, work=True)) if r.returncode == 0 else None


def _legacy_work_text(reg: "Registry", d: Doc) -> str | None:
    """Legacy in-flight work record text from a pre-REQ-53 worktree or branch, if any (pure read-only)."""
    if is_git(reg.root) and owns_branch(reg, d):
        branch = branch_name(d)
        if wt := located(reg.root, branch):
            wp = record_path(reg, d.id, wt)
            if wp.is_file():
                return wp.read_text(encoding="utf-8")
        if exists(reg.root, branch):
            r = git("show", f"{branch}:{record_rel(reg, d.id)}", cwd=reg.root, check=False)
            if r.returncode == 0:
                return r.stdout
        return None
    p = record_path(reg, d.id)
    return p.read_text(encoding="utf-8") if p.is_file() else None


def read_work(reg: "Registry", d: Doc) -> Doc | None:
    """Read d's work record (pure read-only): refs/loom/work/<ID>, else landed commit on main, else archived ref, else legacy worktree/branch copy."""
    p = record_path(reg, d.id)
    owned = reg.owned(d.kind, work=True)
    if reg.ledger.enabled:
        if (text := read_ref(reg.root, work_ref(d.id), d.id)) is not None:
            return load_doc(p, d.kind, text, owned=owned)
        if landed := str(d.meta.get("merged") or "").partition("@")[2]:
            return _git_work(reg, d, landed, p)
        if (text := read_ref(reg.root, archive_work_ref(d.id), d.id)) is not None:
            return load_doc(p, d.kind, text, owned=owned)
        if not _is_finished(reg, d) and (text := _legacy_work_text(reg, d)) is not None:
            return load_doc(p, d.kind, text, owned=owned)
        return None
    if p.is_file():
        return load_doc(p, d.kind, owned=owned)
    if landed := str(d.meta.get("merged") or "").partition("@")[2]:
        return _git_work(reg, d, landed, p)
    return None


def work_doc(reg: "Registry", d: Doc) -> Doc:
    """d's work record; if there is none yet, start one from the work-record sections of the template (not written yet)."""
    if existing := read_work(reg, d):
        return existing
    p = record_path(reg, d.id)
    anchors = {e.anchor for e in reg.entries_of(d.kind) if e.work}
    body_lines = split_front(reg.template(d.kind).read_text(encoding="utf-8"))[1].splitlines()
    parts = [f"# {d.id} {d.meta.get('title', '')}: work record", "",
             "<!-- How it was made: stored in refs/loom/work/" + d.id + " while active and materialized into "
             + record_rel(reg, d.id) + " on merge. Written only via ./loom add / resolve. "
             "The deliverable itself (status, judgments, basis) is in the ledger: ./loom show " + d.id + " -->", ""]
    for b in template_blocks(reg, d.kind):
        if b.anchor in anchors:
            parts += body_lines[b.start:b.own_end]
            if parts[-1].strip():
                parts.append("")
    return Doc(p, d.kind, {"id": d.id, "title": d.meta.get("title", "")}, "\n".join(parts) + "\n",
               [f"id: {d.id}", f"title: {d.meta.get('title', '')}"], reg.owned(d.kind, work=True))


def work_location(reg: "Registry", d: Doc) -> str:
    """Human-readable location of d's work record: records/<ID>.md once landed, refs/loom/archive/work/<ID> if archived, else refs/loom/work/<ID>."""
    if not reg.ledger.enabled:
        return record_rel(reg, d.id)
    if d.meta.get("merged"):
        return record_rel(reg, d.id)
    if ref_head(reg.root, archive_work_ref(d.id)):
        return archive_work_ref(d.id)
    return work_ref(d.id)


def entry_doc(reg: "Registry", d: Doc, e: Entry) -> Doc:
    """Where this kind of entry is written: the work record (lazily importing legacy worktree/branch content on first write), or the deliverable itself."""
    if not separate(reg, e):
        return d
    _require_writable(reg, d)
    return work_doc(reg, d)


def entry_docs(reg: "Registry", d: Doc, e: Entry) -> list[Doc]:
    """Where this kind of entry is read from: the deliverable itself (entries recorded there earlier), plus the work record."""
    if not separate(reg, e):
        return [d]
    w = read_work(reg, d)
    return [d, w] if w else [d]


def _render(doc: Doc) -> str:
    return "---\n" + "\n".join(doc.raw_meta_lines) + "\n---\n" + doc.body


def save_entry_doc(reg: "Registry", d: Doc, target: Doc):
    """Persist after writing an entry: work records commit to refs/loom/work/<ID>; deliverables save to the ledger."""
    if target is d:
        save_doc(d, {"updated": today()})
    else:
        write_ref(reg.root, d.id, _render(target), f"{d.id} work record")


def record(reg: "Registry", d: Doc, name: str, vals: dict) -> tuple[str, str]:
    """Write an entry where it belongs (the deliverable in the ledger, or refs/loom/work/<ID>); returns (id, that line)."""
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
    """Resolve an entry (check it, write its destination) in whichever copy it lives in (ledger or refs/loom/work/<ID>). Returns the changed line."""
    target = resolve_target(reg, d, entry_id)
    line = entry_resolve(target, entry_id, route, reg, append_ids)
    save_entry_doc(reg, d, target)
    return line


def materialize_text(reg: "Registry", d: Doc) -> str | None:
    """Final work-record Markdown to materialize into <work_records>/<ID>.md on merge to main."""
    if not reg.ledger.enabled:
        return None
    if (text := read_ref(reg.root, work_ref(d.id), d.id)) is not None:
        return text
    return _legacy_work_text(reg, d)


def cleanup_landed(reg: "Registry", d: Doc):
    if reg.ledger.enabled:
        delete_ref(reg.root, d.id, reg.ledger.remote, reg.ledger._online())


def cleanup_archived(reg: "Registry", d: Doc):
    if reg.ledger.enabled:
        archive_ref(reg.root, d.id, reg.ledger.remote, reg.ledger._online())


def fetch_work(reg: "Registry", d: Doc):
    if reg.ledger.enabled and reg.ledger._has_remote():
        fetch_work_ref(reg.root, d.id, reg.ledger.remote)


def sync_work(reg: "Registry"):
    if reg.ledger.enabled and reg.ledger._online():
        sync_work_refs(reg.root, reg.ledger.remote, bool(reg.ledger.push))


def snapshot_work(reg: "Registry", id_: str) -> str:
    return ref_head(reg.root, work_ref(id_)) if reg.ledger.enabled else ""


def restore_work(reg: "Registry", id_: str, old_sha: str):
    if reg.ledger.enabled:
        restore_ref(reg.root, id_, old_sha)


def rel(reg: "Registry", p: Path) -> str:
    """Work record path for humans (relative to the executor's workspace)."""
    return os.path.relpath(p, reg.root)
