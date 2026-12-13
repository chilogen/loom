"""Per-deliverable git-ref storage for active work records: refs/loom/work/<ID>.

Active work records live outside refs/heads/ (never dirtying the code worktree) and outside refs/loom/ledger
(zero cross-deliverable lock contention and zero network round-trips on add/resolve).
Each ref stores a single blob <ID>.md at its tree root. On merge to main, merge.py materializes it into
<work_records>/<ID>.md and deletes the ref; on drop, archive_ref moves it to refs/loom/archive/work/<ID>.
"""
from __future__ import annotations

import contextlib
import fcntl
import subprocess
import sys
from pathlib import Path

from .base import die, git

WORK_REF = "refs/loom/work/"
ARCHIVE_WORK_REF = "refs/loom/archive/work/"


def work_ref(id_: str) -> str:
    return f"{WORK_REF}{id_}"


def archive_work_ref(id_: str) -> str:
    return f"{ARCHIVE_WORK_REF}{id_}"


def ref_head(root: Path, ref: str) -> str:
    r = git("rev-parse", "-q", "--verify", f"{ref}^{{commit}}", cwd=root, check=False)
    return r.stdout.strip() if r.returncode == 0 else ""


def read_ref(root: Path, ref: str, id_: str) -> str | None:
    r = git("show", f"{ref}:{id_}.md", cwd=root, check=False)
    return r.stdout if r.returncode == 0 else None


@contextlib.contextmanager
def _lock(root: Path, id_: str):
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root).stdout.strip())
    state = common / "loom"
    state.mkdir(parents=True, exist_ok=True)
    with open(state / f"work-{id_}.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def _git_input(root: Path, input_text: str, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, input=input_text, capture_output=True, text=True)
    if r.returncode != 0:
        die(f"git {' '.join(args)} failed:\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def write_ref(root: Path, id_: str, text: str, msg: str = "") -> str:
    """Commit text as <id_>.md on refs/loom/work/<id_> under a per-deliverable lock; returns the tip SHA."""
    ref = work_ref(id_)
    with _lock(root, id_):
        blob = _git_input(root, text, "hash-object", "-w", "--stdin")
        tree = _git_input(root, f"100644 blob {blob}\t{id_}.md\n", "mktree")
        parent = ref_head(root, ref)
        if parent and git("rev-parse", f"{parent}^{{tree}}", cwd=root).stdout.strip() == tree:
            return parent
        cmd = ["commit-tree", tree, *(["-p", parent] if parent else []), "-F", "-"]
        new = _git_input(root, (msg or f"{id_} work record") + "\n", *cmd)
        git("update-ref", ref, new, parent, cwd=root)
        return new


def restore_ref(root: Path, id_: str, old_sha: str):
    """Restore refs/loom/work/<id_> to old_sha (or delete it if old_sha is empty); used for atomic batch rollback."""
    ref = work_ref(id_)
    with _lock(root, id_):
        if old_sha:
            git("update-ref", ref, old_sha, cwd=root)
        else:
            git("update-ref", "-d", ref, cwd=root, check=False)


def delete_ref(root: Path, id_: str, remote: str = "", push: bool = False):
    """Delete refs/loom/work/<id_> locally and (best-effort) on remote when online."""
    ref = work_ref(id_)
    with _lock(root, id_):
        if ref_head(root, ref):
            git("update-ref", "-d", ref, cwd=root, check=False)
    if push and remote:
        git("push", "-q", remote, f":{ref}", cwd=root, check=False)


def archive_ref(root: Path, id_: str, remote: str = "", push: bool = False):
    """Move refs/loom/work/<id_> to refs/loom/archive/work/<id_> and remove the active ref."""
    ref = work_ref(id_)
    with _lock(root, id_):
        tip = ref_head(root, ref)
        if not tip:
            return
        git("update-ref", archive_work_ref(id_), tip, cwd=root)
        git("update-ref", "-d", ref, cwd=root, check=False)
    if push and remote:
        git("push", "-q", remote, f":{ref}", cwd=root, check=False)


def _ancestor(root: Path, a: str, b: str) -> bool:
    return git("merge-base", "--is-ancestor", a, b, cwd=root, check=False).returncode == 0


def _reconcile_one(root: Path, remote: str, ref: str, local: str, rsha: str, push: bool):
    if rsha == local:
        return
    if not rsha:
        if push and local:
            git("push", "-q", remote, f"{ref}:{ref}", cwd=root, check=False)
        return
    if git("fetch", "-q", remote, ref, cwd=root, check=False).returncode != 0:
        return
    if not local or _ancestor(root, local, rsha):
        git("update-ref", ref, rsha, *([local] if local else []), cwd=root)
    elif _ancestor(root, rsha, local):
        if push:
            git("push", "-q", remote, f"{ref}:{ref}", cwd=root, check=False)
    else:
        print(f"warning: {ref} diverged between local ({local[:12]}) and {remote} ({rsha[:12]}); keeping local", file=sys.stderr)


def fetch_work_ref(root: Path, id_: str, remote: str):
    """Best-effort fetch of refs/loom/work/<id_> from remote (fast-forward if remote is ahead)."""
    ref = work_ref(id_)
    r = git("ls-remote", remote, ref, cwd=root, check=False)
    if r.returncode != 0 or not r.stdout.strip():
        return
    rsha = r.stdout.split()[0]
    with _lock(root, id_):
        _reconcile_one(root, remote, ref, ref_head(root, ref), rsha, push=False)


def sync_work_refs(root: Path, remote: str, push: bool):
    """Sync all refs/loom/work/* refs with remote (best-effort; non-fatal when offline)."""
    r = git("ls-remote", remote, f"{WORK_REF}*", cwd=root, check=False)
    if r.returncode != 0:
        return
    remote_map = {}
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].startswith(WORK_REF):
            remote_map[parts[1]] = parts[0]
    local_r = git("for-each-ref", "--format=%(refname) %(objectname)", WORK_REF, cwd=root, check=False)
    local_map = {}
    if local_r.returncode == 0:
        for line in local_r.stdout.splitlines():
            parts = line.split()
            if len(parts) == 2:
                local_map[parts[0]] = parts[1]
    for ref in sorted(set(local_map) | set(remote_map)):
        id_ = ref[len(WORK_REF):]
        with _lock(root, id_):
            _reconcile_one(root, remote, ref, ref_head(root, ref), remote_map.get(ref, ""), push=push)
