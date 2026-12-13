"""Read-only .ledger/ snapshot export and cleanup."""
from __future__ import annotations

import shutil
import stat
import subprocess
from pathlib import Path

from .base import git
from .identity import blob_sha

SNAPSHOT_README = "README.md"     # the snapshot's own notes: which ledger commit it was exported from; a file of the same name at the ledger root isn't exported


def _put(p: Path, data: bytes):
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() or p.is_symlink():
        p.unlink()
    p.write_bytes(data)
    p.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)


def export_snapshot(ledger):
    """Export the ledger as a read-only snapshot under .ledger/: rewrite only files that differ from the ledger, delete extras, and README says which commit it was exported from."""
    if not ledger.enabled:
        return
    head = ledger.head()
    snap = ledger.snapshot
    want: dict[str, str] = {}
    if head:
        out = git("ls-tree", "-r", "-z", head, cwd=ledger.root).stdout
        for item in filter(None, out.split("\0")):
            meta, path = item.split("\t", 1)
            if path != SNAPSHOT_README:
                want[path] = meta.split()[2]
    snap.mkdir(exist_ok=True)
    have = {p.relative_to(snap).as_posix(): p for p in snap.rglob("*") if p.is_file() or p.is_symlink()}
    stale = [path for path, sha in want.items()
             if path not in have or have[path].is_symlink() or blob_sha(have[path].read_bytes()) != sha]
    if stale:
        data = subprocess.run(["git", "cat-file", "--batch"], cwd=ledger.root, capture_output=True,
                              input="".join(want[p] + "\n" for p in stale).encode()).stdout
        pos = 0
        for path in stale:
            header_end = data.index(b"\n", pos)
            size = int(data[pos:header_end].split()[2])
            body = data[header_end + 1:header_end + 1 + size]
            pos = header_end + 1 + size + 1
            _put(snap / path, body)
    for path, p in have.items():
        if path not in want and path != SNAPSHOT_README:
            p.unlink()
    for d in sorted((d for d in snap.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts)):
        if not any(d.iterdir()):
            d.rmdir()
    when = git("log", "-1", "--format=%ci", head, cwd=ledger.root).stdout.strip() if head else ""
    readme = (f"# Read-only snapshot of the shared ledger\n\n"
              f"Exported from commit `{head or '(no commit yet)'}` of ledger `{ledger.ref}`" + (f" ({when})" if when else "") + ".\n\n"
              "This is only for humans to browse: `./loom` never reads it, edits here are not posted, and the next run of `./loom` overwrites them."
              "To change deliverables use `./loom` (set / add / write …); the board is `./loom board`. If deleted, re-export with `./loom ledger snapshot`.\n")
    r = snap / SNAPSHOT_README
    if not r.is_file() or r.read_text(encoding="utf-8") != readme:
        _put(r, readme.encode())


def drop_snapshot(ledger):
    if ledger.enabled and ledger.snapshot.exists():
        for p in ledger.snapshot.rglob("*"):
            if p.is_file():
                p.chmod(stat.S_IRUSR | stat.S_IWUSR)
        shutil.rmtree(ledger.snapshot)
