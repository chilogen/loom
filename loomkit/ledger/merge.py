"""Merge: a deliverable's branch is squashed into one commit on main, and the two histories point at each other (design/two-histories.md "When merging into main, the two histories point at each other").

Commits on main start with the deliverable's ID and carry pointers back to the ledger:
  Loom-Id       the deliverable
  Loom-Ledger   the ledger commit at the moment of merging, fetchable by everyone (the deliverable's text of the time is there)
  Loom-Session  every session in the ledger that handled this deliverable
The ledger in turn records this commit on main (the merge event, the merged field). When to merge and into where is decided by the practice
(the kind declares merge = { at = "<status>", into = "<main>" }, or the module's own merge command); the pointers are given here, the same for every practice.
"""
from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

from .base import die, git, is_git, worktree_of
from .document import Doc
from .own_branch import branch_name, current_branch, exists, merge_rule, trunk
from .work import record_path

if TYPE_CHECKING:
    from .registry import Registry


def pointers(reg: "Registry", id_: str) -> list[str]:
    """The trailers the commit merging id_ into main should carry. The ledger commit is first pushed somewhere everyone can fetch it, then used as the pointer."""
    out = [f"Loom-Id: {id_}"]
    if reg.ledger.enabled and (head := reg.ledger.published()):
        out.append(f"Loom-Ledger: {head}")
        out += [f"Loom-Session: {s}" for s in reg.ledger.sessions(id_)]
    return out


def message(reg: "Registry", d: Doc) -> str:
    return f"[{d.id}] {d.meta.get('title', '')}".rstrip() + "\n\n" + "\n".join(pointers(reg, d.id)) + "\n"


def due(reg: "Registry", d: Doc, status: str) -> tuple[str, str]:
    """Whether to merge on entering status: if so, return (branch, main). The branch is the deliverable's own (own_branch.py);
    if it has none (the work was done on main), there is nothing to merge."""
    m = merge_rule(reg, d)
    if not m or m.get("at") != status or not is_git(reg.root):
        return "", ""
    into, branch = trunk(reg, d), branch_name(d)
    if branch == into or not exists(reg.root, branch) or not exists(reg.root, into):
        return "", ""
    return branch, into


def _not_clean(reg: "Registry", d: Doc, branch: str, into: str, status: str):
    die(f"{branch} no longer lands cleanly on {into} (conflicts): first ./loom enter {d.id} to bring it up to date with {into}, "
        f"then ./loom set {d.id} status={status}")


def precheck(reg: "Registry", d: Doc, status: str):
    """Before entering a status that merges: the workspace is on the deliverable's own branch (the scenarios it runs and the work record it commits
    come from this workspace), with no uncommitted changes (except the work record, committed along with the merge), and it merges cleanly with main."""
    branch, into = due(reg, d, status)
    if not branch:
        return
    if current_branch(reg.root) != branch:
        die(f"{d.id} → {status} verifies and lands the work of this workspace, which isn't on {branch}: "
            f"first ./loom enter {d.id}, then ./loom set {d.id} status={status}")
    rec = record_path(reg, d.id).relative_to(reg.root).as_posix()
    dirty = [l[3:] for l in git("status", "--porcelain", "--untracked-files=no", cwd=reg.root).stdout.splitlines()
             if l[3:].strip('"') != rec]
    if dirty:
        die(f"{d.id} → {status} needs to squash {branch} into one commit on {into}, but the branch has uncommitted changes: {', '.join(dirty[:5])}. Commit first")
    if git("merge-tree", "--write-tree", into, branch, cwd=reg.root, check=False).returncode != 0:
        _not_clean(reg, d, branch, into, status)


def land(reg: "Registry", d: Doc, branch: str, into: str) -> str:
    """Squash branch, checked out here, into one commit with pointers on into (work record included) and delete the branch; returns the new commit on main.
    The caller records it in the ledger."""
    root = reg.root
    rec = record_path(reg, d.id)
    if rec.is_file() and git("status", "--porcelain", "--", str(rec), cwd=root).stdout.strip():
        git("add", "--", str(rec), cwd=root)
        git("commit", "-q", "-m", f"[{d.id}] work record", "--", str(rec), cwd=root)
    r = git("merge-tree", "--write-tree", into, branch, cwd=root, check=False)
    if r.returncode != 0:
        _not_clean(reg, d, branch, into, str(merge_rule(reg, d).get("at", "")))
    tree = r.stdout.split()[0]
    msg = message(reg, d)
    there = worktree_of(root, into)
    if there:                                  # main is checked out in another worktree: squash there, and its files follow
        if git("status", "--porcelain", "--untracked-files=no", cwd=there).stdout.strip():
            die(f"the worktree {there} of {into} has uncommitted changes; can't merge into it")
        git("merge", "--squash", "-q", branch, cwd=there)
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-F", "-"], cwd=there, input=msg, text=True, check=True)
        sha = git("rev-parse", into, cwd=root).stdout.strip()
    else:
        old = git("rev-parse", f"refs/heads/{into}", cwd=root).stdout.strip()
        c = subprocess.run(["git", "commit-tree", tree, "-p", old, "-F", "-"], cwd=root, input=msg,
                           capture_output=True, text=True)
        if c.returncode != 0:
            die(f"the commit on main wasn't created: {c.stderr.strip()}")
        sha = c.stdout.strip()
        git("update-ref", f"refs/heads/{into}", sha, old, cwd=root)
        git("switch", "-q", into, cwd=root)
    if current_branch(root) == branch:
        git("switch", "-q", "--detach", into, cwd=root)
    git("branch", "-D", branch, cwd=root)
    print(f"  ✓ {branch} → {into}: one commit {sha[:12]}, branch deleted")
    return sha


def stray_pointers(reg: "Registry") -> list[str]:
    """Pointers on main that point outside the ledger (Loom-Ledger not in the ledger's history). The ledger is append-only, so what was valid stays valid; an invalid one means someone rewrote the ledger."""
    if not reg.ledger.enabled or not reg.ledger.head():
        return []
    trunks = {str((k.get("merge") or {}).get("into", "")) for k in reg.kinds.values()} | {"main"}
    out = []
    for t in sorted(x for x in trunks if x):
        if git("rev-parse", "-q", "--verify", f"refs/heads/{t}", cwd=reg.root, check=False).returncode != 0:
            continue
        log = git("log", f"refs/heads/{t}", "--format=%H%x1f%(trailers:key=Loom-Ledger,valueonly,separator=%x1f)%x1e",
                  cwd=reg.root).stdout
        for rec in log.split("\x1e"):
            sha, _, ptrs = rec.strip("\n").partition("\x1f")
            for p in filter(None, ptrs.split("\x1f")):
                if git("merge-base", "--is-ancestor", p, reg.ledger.ref, cwd=reg.root, check=False).returncode != 0:
                    out.append(f"commit {sha[:12]} on {t} points outside the ledger: Loom-Ledger {p} (not in the history of ledger {reg.ledger.ref})")
    return out
