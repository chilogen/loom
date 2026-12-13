"""A deliverable's own branch: a kind that declares merge gives each of its deliverables exactly one branch, from the moment it exists.

The name is computed, not stored: the ID and slug, i.e. the ledger file name without its priority tier (REQ-27-…).
Work on it happens on that branch and in one workspace (./loom enter); merging takes this branch, whichever is checked out;
when the deliverable ends without merging, the branch is kept out of everyday sight under refs/loom/archive/<branch>.
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from .base import git, is_git, main_worktree, worktree_of
from .document import Doc

if TYPE_CHECKING:
    from .registry import Registry

ARCHIVE = "refs/loom/archive/"


def merge_rule(reg: "Registry", d: Doc) -> dict:
    """The practice's merge declaration for this kind of deliverable: {at, into}; empty if not declared."""
    return reg.kinds[d.kind].get("merge") or {}


def trunk(reg: "Registry", d: Doc) -> str:
    return str(merge_rule(reg, d).get("into", "main"))


def branch_name(d: Doc) -> str:
    """ID and slug: the ledger file name without the priority tier."""
    _, found, tail = d.path.stem.partition(d.id)
    slug = tail.lstrip("-") if found else ""
    return f"{d.id}-{slug}" if slug else d.id


def owns_branch(reg: "Registry", d: Doc) -> bool:
    return bool(merge_rule(reg, d))


def exists(root: Path, branch: str) -> bool:
    return git("rev-parse", "-q", "--verify", f"refs/heads/{branch}", cwd=root, check=False).returncode == 0


def current_branch(root: Path) -> str:
    r = git("symbolic-ref", "-q", "--short", "HEAD", cwd=root, check=False)
    return r.stdout.strip() if r.returncode == 0 else ""


def here(root: Path) -> Path:
    return Path(git("rev-parse", "--show-toplevel", cwd=root).stdout.strip()).resolve()


def elsewhere(root: Path, branch: str) -> Path | None:
    """The other worktree that has branch checked out; None if it's checked out nowhere or here."""
    wt = worktree_of(root, branch)
    return wt if wt and wt.resolve() != here(root) else None


def archive(reg: "Registry", d: Doc):
    """The deliverable ended without merging: its active work ref moves to refs/loom/archive/work/<ID>, its workspace is removed (workspace.retire),
    and its branch moves to refs/loom/archive/<branch> and is deleted. The work stays reachable, out of git branch and git tag."""
    from .work import cleanup_archived
    from .workspace import retire
    root = reg.root
    if is_git(root):
        cleanup_archived(reg, d)
    if not owns_branch(reg, d) or not is_git(root):
        return
    name = branch_name(d)
    if not exists(root, name):
        return
    wt = worktree_of(root, name)
    if wt and wt.resolve() != main_worktree(root).resolve():
        if not retire(root, wt):                     # its own workspace ends with it, when nothing there would be lost
            print(f"  ! {name} is checked out in {wt}: not archived")
            return
    elif wt and wt.resolve() != here(root):
        print(f"  ! {name} is checked out in {wt}: not archived; leave it there, then delete it by hand")
        return
    elif wt:
        git("switch", "-q", "--detach", cwd=root)
    root = main_worktree(root)                       # the caller may have stood in the workspace just removed
    tip = git("rev-parse", f"refs/heads/{name}", cwd=root).stdout.strip()
    git("update-ref", ARCHIVE + name, tip, cwd=root)
    git("branch", "-D", name, cwd=root)
    print(f"  ✓ {name} archived as {ARCHIVE}{name} (git log {ARCHIVE}{name}), branch deleted")
