"""Merge: a deliverable's branch is squashed into one commit on main, and the two histories point at each other (design/two-histories.md "When merging into main, the two histories point at each other").

Commits on main start with the deliverable's ID and carry pointers back to the ledger:
  Loom-Id       the deliverable
  Loom-Ledger   the ledger commit at the moment of merging, fetchable by everyone (the deliverable's text of the time is there)
  Loom-Session  every session in the ledger that handled this deliverable
The ledger in turn records this commit on main (the merge event, the merged field). When to merge and into where is decided by the practice
(the kind declares merge = { at = "<status>", into = "<main>" }, or the module's own merge command); the pointers are given here, the same for every practice.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from .base import die, git, is_git, worktree_of
from .branch import detect_session
from .document import Doc
from .own_branch import branch_name, current_branch, exists, merge_rule, trunk
from .workspace import located
from .work import cleanup_landed, materialize_text, record_rel

if TYPE_CHECKING:
    from .registry import Registry


def pointers(reg: "Registry", id_: str) -> list[str]:
    """The trailers the commit merging id_ into main should carry. The ledger commit is first pushed somewhere everyone can fetch it, then used as the pointer."""
    out = [f"Loom-Id: {id_}"]
    if reg.ledger.enabled and (head := reg.ledger.published()):
        out.append(f"Loom-Ledger: {head}")
        sessions = reg.ledger.sessions(id_)
        if (now := detect_session()) and now not in sessions:      # the session landing it handled it too, though completion is registered after landing
            sessions.append(now)
        out += [f"Loom-Session: {s}" for s in sessions]
    return out


def message(reg: "Registry", d: Doc) -> str:
    trailers = pointers(reg, d.id)
    for _, answer in reg.ask("land", d):
        trailers.extend(line.strip() for line in answer.splitlines() if line.strip())
    return f"[{d.id}] {d.meta.get('title', '')}".rstrip() + "\n\n" + "\n".join(trailers) + "\n"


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


def precheck(reg: "Registry", d: Doc, status: str):
    """Before entering a status that merges (and again after acceptance): this is the deliverable's workspace, on its own branch (the acceptance run
    and the work record committed come from here), with no uncommitted changes (except the work record, committed along with the merge), and the branch
    already contains the latest commit of main — what was accepted is exactly what lands."""
    branch, into = due(reg, d, status)
    if not branch:
        return
    if current_branch(reg.root) != branch:
        wt = located(reg.root, branch)
        die(f"{d.id} → {status} verifies and lands the work of its own workspace, and this one isn't on {branch}: "
            + (f"run it in {wt}" if wt else f"first ./loom enter {d.id} (it names the workspace), then run it there")
            + f" (./loom enter {d.id} brings it up to date; then ./loom set {d.id} status={status})")
    dirty = [l[3:] for l in git("status", "--porcelain", "--untracked-files=all", cwd=reg.root).stdout.splitlines()]
    if dirty:
        die(f"{d.id} → {status} needs to squash {branch} into one commit on {into}, but the branch has uncommitted changes: {', '.join(dirty[:5])}. Commit first")
    if git("merge-base", "--is-ancestor", into, branch, cwd=reg.root, check=False).returncode != 0:
        die(f"{branch} doesn't contain the latest {into}: what would land hasn't been accepted together. First ./loom enter {d.id} to bring it "
            f"up to date with {into}, then ./loom set {d.id} status={status}")


def _inject_into_tree(root: Path, tree: str, rel_path: str, text: str) -> str:
    """Return a new tree SHA equal to tree with rel_path set to text (overwriting any existing entry)."""
    blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=root, input=text, capture_output=True, text=True, check=True).stdout.strip()
    fd, tmp = tempfile.mkstemp(prefix="loom-land-index-")
    os.close(fd)
    os.unlink(tmp)
    env = {**os.environ, "GIT_INDEX_FILE": tmp}
    try:
        subprocess.run(["git", "read-tree", tree], cwd=root, env=env, capture_output=True, text=True, check=True)
        subprocess.run(["git", "update-index", "--add", "--cacheinfo", f"100644,{blob},{rel_path}"],
                       cwd=root, env=env, capture_output=True, text=True, check=True)
        return subprocess.run(["git", "write-tree"], cwd=root, env=env, capture_output=True, text=True, check=True).stdout.strip()
    finally:
        Path(tmp).unlink(missing_ok=True)


def land(reg: "Registry", d: Doc, branch: str, into: str) -> str:
    """Squash branch, checked out here, into one commit with pointers on into (materializing records/<ID>.md from refs/loom/work/<ID>) and delete the branch; returns the new commit on main.
    The caller records it in the ledger."""
    root = reg.root
    work_text = materialize_text(reg, d)
    rec_rel = record_rel(reg, d.id)
    tree = git("rev-parse", f"{branch}^{{tree}}", cwd=root).stdout.strip()      # the branch sits on main (precheck): its tree is what lands
    msg = message(reg, d)
    there = worktree_of(root, into)
    if there:                                  # main is checked out in another worktree: squash there, and its files follow
        if dirty := git("status", "--porcelain", "--untracked-files=no", cwd=there).stdout.splitlines():
            die(f"the worktree {there} of {into} has uncommitted changes ({', '.join(l[3:] for l in dirty[:5])}); can't merge into it. "
                f"Commit or put them away there, then run the same command again")
        git("merge", "--squash", "-q", branch, cwd=there)
        if work_text is not None:
            dst = there / rec_rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(work_text, encoding="utf-8")
            git("add", "-f", "--", rec_rel, cwd=there)
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-F", "-"], cwd=there, input=msg, text=True, check=True)
        sha = git("rev-parse", into, cwd=root).stdout.strip()
    else:
        if work_text is not None:
            tree = _inject_into_tree(root, tree, rec_rel, work_text)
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
    cleanup_landed(reg, d)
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
