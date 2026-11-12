"""./loom upgrade: change the lock — make the project use another engine commit. The only change in the project is one line in the lock, plus generated files reassembled by the new engine."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from ..ledger.base import die, git, loom_version, read_lock, write_lock
from ..ledger.registry import Registry
from ..assembly.sync import WRAPPER_FILE


def resolve(root: Path, source: str, ref: str) -> str:
    """Which commit the source's ref (default its HEAD) is at now. If the source is a path ("." is this repository itself), ask it directly; otherwise ask the remote."""
    local = (root / Path(source).expanduser()) if not re.match(r"^[\w+.-]+://|^[\w.-]+@[\w.-]+:", source) else None
    if local is not None:
        if not local.is_dir():
            die(f"the engine source {source} doesn't exist")
        r = git("rev-parse", "--verify", "-q", f"{ref or 'HEAD'}^{{commit}}", cwd=local, check=False)
        if r.returncode != 0:
            die(f"{source} has no {ref or 'HEAD'}")
        return r.stdout.strip()
    if re.fullmatch(r"[0-9a-f]{40}", ref or ""):
        return ref
    r = subprocess.run(["git", "ls-remote", source, ref or "HEAD"], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        die(f"can't ask {source} for {ref or 'HEAD'}:\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.split()[0]


def cmd_upgrade(reg: Registry, a):
    root = reg.root
    old_source, old = read_lock(root)
    source = a.source or old_source
    if not source:
        die("this project has no lock yet (loom.lock): give where the engine comes from with --source")
    new = resolve(root, source, a.ref)
    if (source, new) == (old_source, old):
        print(f"already at {new[:12]} of {source}; nothing to switch to")
        return
    print(f"engine {old[:12] or '(none)'} → {new[:12]} ({source})")
    if a.dry_run:
        print("(--dry-run) nothing changed")
        return
    write_lock(root, source, new)
    sys.stdout.flush()
    loom = str(root / WRAPPER_FILE)                     # continue with the new version: it fetches the engine by the new lock, reassembles generated files and checks
    r = subprocess.run([loom, "version"], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        write_lock(root, old_source, old)
        die(f"the new version can't be fetched or won't run; the lock wasn't changed:\n{(r.stderr or r.stdout).strip()}")
    print(f"Loom {loom_version()} → {r.stdout.splitlines()[0].removeprefix('Loom ')}")
    sys.stdout.flush()
    subprocess.run([loom, "sync"], cwd=root)
    subprocess.run([loom, "check"], cwd=root)
