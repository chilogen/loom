"""A deliverable's workspace: the one git worktree that has its own branch (own_branch.py) checked out.

Taking an order and entering both locate it, or create it: by default a sibling of the main checkout, ../<project>_worktree/<ID>/,
computed from the main checkout, never from where the caller stands. A branch already checked out somewhere (a harness's worktree,
older work in the original checkout) is reused where it is. Git's worktree registration is the authority: nothing else records where work lives.
The caller's own checkout, index and unfinished files are never moved. Completion (./loom set <ID> status=<merge.at>) is serialized
across all worktrees by one file lock in the git common directory, held through checking, acceptance, landing and registration.
A workspace ends with its deliverable (landed, or archived when it ends without merging): it is removed only when nothing in it would be lost.
"""
from __future__ import annotations

import contextlib
import fcntl
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from .base import die, git, main_worktree
from .document import Doc
from .own_branch import branch_name, exists, trunk

if TYPE_CHECKING:
    from .registry import Registry

READY = "workspace:ready"


def git_path(root: Path, name: str) -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-path", name, cwd=root).stdout.strip())


def common_dir(root: Path) -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root).stdout.strip())


def rebasing(root: Path) -> str:
    """The branch whose rebase is in progress in this worktree; empty if none."""
    for d in ("rebase-merge", "rebase-apply"):
        f = git_path(root, d) / "head-name"
        if f.is_file():
            return f.read_text().strip().removeprefix("refs/heads/")
    return ""


def located(root: Path, branch: str) -> Path | None:
    """The worktree holding branch: checked out there, or being rebased there (git then lists it as detached)."""
    paths, on = [], {}
    for line in git("worktree", "list", "--porcelain", cwd=root, check=False).stdout.splitlines():
        if line.startswith("worktree "):
            paths.append(Path(line[9:]))
        elif line.startswith("branch refs/heads/"):
            on[paths[-1]] = line[18:]
    for p in paths:
        if p.is_dir() and (on.get(p) == branch or (p not in on and rebasing(p) == branch)):
            return p
    return None


def default_path(root: Path, d: Doc) -> Path:
    main = main_worktree(root)
    return main.parent / f"{main.name}_worktree" / d.id


@contextlib.contextmanager
def _flock(root: Path, name: str, waiting: str = ""):
    with open(common_dir(root) / name, "w") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            if waiting:
                print(waiting, file=sys.stderr, flush=True)
            fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def completing(root: Path):
    """The completion lock: one at a time checks, accepts, lands and registers; the operating system releases it however the process ends.
    Always taken before any ledger transaction, never while holding the ledger's write lock."""
    return _flock(root, "loom-complete.lock", "another completion is being accepted and landed: waiting for it to finish…")


def workspace(reg: "Registry", d: Doc) -> tuple[Path, bool]:
    """Locate d's workspace, or create it at the default place from the target branch's committed version. Returns (path, created).
    Dies, touching nothing, when the default place is taken by something else."""
    root, branch, into = reg.root, branch_name(d), trunk(reg, d)
    with _flock(root, "loom-workspace.lock"):
        if wt := located(root, branch):
            return wt, False
        if not exists(root, branch) and not exists(root, into):
            die(f"{into} doesn't exist: there's nothing to branch {branch} from")
        path = default_path(root, d)
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            die(f"{d.id}'s workspace would be {path}, but that place is occupied by something that isn't a worktree of {branch}. "
                f"Nothing there was touched and nothing was claimed: move it away, then run the same command again")
        path.parent.mkdir(parents=True, exist_ok=True)
        git("worktree", "prune", cwd=root, check=False)
        args = [str(path), branch] if exists(root, branch) else ["-b", branch, str(path), into]
        r = git("worktree", "add", "-q", *args, cwd=root, check=False)
        if r.returncode != 0:
            die(f"couldn't create {d.id}'s workspace {path} on {branch}:\n{(r.stderr or r.stdout).strip()}")
        return path, True


def ready(reg: "Registry", d: Doc, path: Path):
    """Deterministic preparation, run in the workspace by its own lock and configuration: each module's workspace:ready hook.
    A failure keeps the files and names the place; the caller hasn't claimed anything yet."""
    from .base import LOOM_DIR
    from .registry import Registry
    if path.resolve() == reg.root.resolve():
        there = reg
    else:
        there = Registry(path)
    if not any(h.get("on") == READY for h in there.hooks):
        return
    wrapper = path / "loom"
    cmd = [str(wrapper)] if wrapper.is_file() else [sys.executable, str(LOOM_DIR / "loom.py"), "--root", str(path)]
    r = subprocess.run([*cmd, "hook", READY, "--id", d.id], cwd=path, capture_output=True, text=True)
    if r.returncode != 0:
        die(f"preparing {d.id}'s workspace {path} failed; its files are kept as they are and nothing was claimed:\n"
            f"{(r.stdout + r.stderr).strip()}")


def retire(root: Path, wt: Path) -> bool:
    """The deliverable is over: remove its workspace wt, never the main checkout, and only when nothing in it would be lost (no uncommitted
    or untracked files; ignored files are this machine's state). A jitr profile registered there is unregistered first. Returns whether it was removed;
    when it isn't, says why and leaves everything as it was."""
    from ..assembly.rules import jitr_forget
    main = main_worktree(root)
    if wt.resolve() == main.resolve() or not wt.is_dir():
        return False
    if left := git("status", "--porcelain", cwd=wt).stdout.splitlines():
        print(f"  ! workspace {wt} kept: it has uncommitted or untracked files ({', '.join(l[3:] for l in left[:5])}). "
              f"Once they're safe elsewhere: git worktree remove {wt}")
        return False
    if not jitr_forget(wt):
        print(f"  ! workspace {wt} kept, so its jitr profile isn't left registered at a path that's gone")
        return False
    inside = Path.cwd().resolve().is_relative_to(wt.resolve())
    r = git("worktree", "remove", str(wt), cwd=main, check=False)
    if r.returncode != 0:
        print(f"  ! workspace {wt} kept: {(r.stderr or r.stdout).strip()}")
        return False
    print(f"  ✓ workspace {wt} removed" + (f"; continue from {main}" if inside else ""))
    return True
