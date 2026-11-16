"""Read main's path or line history and join commit pointers to the current ledger."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from ..ledger.base import die, git
from ..ledger.pipeline import Pipeline


def history(reg, spec):
    match = re.fullmatch(r"(.+):(\d+)-(\d+)", spec)
    raw = match[1] if match else spec
    path = Path(raw)
    if path.is_absolute():
        try:
            path = path.relative_to(reg.root)
        except ValueError:
            die(f"path is outside the repository: {raw}")
    if ".." in path.parts:
        die(f"invalid repository path: {raw}")
    name = path.as_posix()
    # Literal pathspecs keep filenames containing glob characters literal.
    literal = ":(top)" if name == "." else f":(top,literal){name}"
    if match:
        start, end = int(match[2]), int(match[3])
        blob = subprocess.run(["git", "show", f"main:{name}"], cwd=reg.root, capture_output=True)
        if blob.returncode or b"\0" in blob.stdout:
            die(f"line ranges need a text file on main: {raw}")
        if not 1 <= start <= end <= len(blob.stdout.splitlines()):
            die(f"invalid line range for {raw}: {start}-{end}")
        args = ["log", "--format=%H", "--no-patch", f"-L{start},{end}:{name}", "main"]
    else:
        # History also permits paths deleted from main.
        args = ["log", "--format=%H", "main", "--", literal]
    commits = git(*args, cwd=reg.root).stdout.splitlines()
    if not commits:
        die(f"no committed history on main for {spec}")
    return set(commits)


def cmd_trace(reg, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    selected = set()
    for spec in a.paths:
        selected.update(history(reg, spec))
    # Ordering comes from main, never from argument order or commit timestamps.
    seen = set()
    for sha in git("rev-list", "--reverse", "main", cwd=reg.root).stdout.splitlines():
        if sha not in selected:
            continue
        ids = git("show", "-s", "--format=%(trailers:key=Loom-Id,valueonly)", sha,
                  cwd=reg.root).stdout.split()
        if not ids:
            title = git("show", "-s", "--format=%s", sha, cwd=reg.root).stdout.strip()
            print(f"{sha[:7]} [no Loom-Id] {title}")
        for id_ in dict.fromkeys(ids):
            if id_ in seen:
                continue
            seen.add(id_)
            d = pl.docs.get(id_)
            if d is None:
                print(f"{id_} [missing] {sha[:7]}")
                continue
            newer = pl.superseded_by(id_)
            suffix = " — superseded by " + ", ".join(x.id for x in newer) if newer else ""
            print(f"{id_} [{d.status}] {d.meta.get('title', '')}{suffix}")
