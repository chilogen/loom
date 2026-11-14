"""A deliverable's own branch: a kind that declares merge gives each of its deliverables exactly one branch, from the moment it exists.

The name is computed, not stored: the ID and slug, i.e. the ledger file name without its priority tier (REQ-27-…).
Work on it happens on that branch and in one workspace (./loom enter); merging takes this branch, whichever is checked out;
when the deliverable ends without merging, the branch is kept out of everyday sight under refs/loom/archive/<branch>.
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from .base import git, is_git, worktree_of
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
    """The deliverable ended without merging: its branch moves to refs/loom/archive/<branch> and is deleted. The work stays reachable, out of git branch and git tag."""
    root = reg.root
    if not owns_branch(reg, d) or not is_git(root):
        return
    name = branch_name(d)
    if not exists(root, name):
        return
    if wt := elsewhere(root, name):
        print(f"  ! {name} is checked out in {wt}: not archived; leave it there, then delete it by hand")
        return
    if current_branch(root) == name:
        git("switch", "-q", "--detach", cwd=root)
    tip = git("rev-parse", f"refs/heads/{name}", cwd=root).stdout.strip()
    git("update-ref", ARCHIVE + name, tip, cwd=root)
    git("branch", "-D", name, cwd=root)
    print(f"  ✓ {name} archived as {ARCHIVE}{name} (git log {ARCHIVE}{name}), branch deleted")
