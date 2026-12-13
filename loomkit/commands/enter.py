"""./loom enter <ID> [--abort]: locate or create the deliverable's workspace (ledger/workspace.py) and bring its branch up to date with main.

No branch yet: its worktree is created from main's committed version. A branch already there: its worktree is reused where it is (created if it has none),
and the branch is rebased onto main when main has moved — which needs that workspace clean; unfinished work stays when no rebase is needed.
loom runs every git step, in that workspace; the Agent only edits files there. On a conflict it stops, names the workspace and the files and says to run
the same command again, which stages them and carries the rebase on, until the branch sits on main. --abort restores that workspace's branch.
Entering doesn't claim, doesn't change status, and never switches or moves the caller's checkout.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from ..assembly.rules import jitr_setup
from ..ledger.base import die, git, is_git, main_worktree
from ..ledger.document import Doc
from ..ledger.own_branch import branch_name, owns_branch, trunk
from ..ledger.pipeline import Pipeline
from ..ledger.registry import Registry
from ..ledger.work import fetch_work
from ..ledger.workspace import located, ready, rebasing, workspace

MARKER = re.compile(r"^(<{7}|>{7})( |$)", re.M)


def _conflicted(root: Path) -> list[str]:
    return [l for l in git("diff", "--name-only", "--diff-filter=U", cwd=root).stdout.splitlines() if l]


def _rebase(root: Path, *args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "rebase", *args], cwd=root, capture_output=True, text=True,
                          env={**os.environ, "GIT_EDITOR": "true"})


def _stop(root: Path, id_: str, branch: str, into: str, files: list[str]):
    die(f"bringing {branch} up to date with {into} stopped on conflicts in {root}: {', '.join(files)}\n"
        f"  Resolve these files there (edit them only, no git commands), then run ./loom enter {id_} again: loom carries the rebase on.\n"
        f"  To give up and restore the branch: ./loom enter {id_} --abort")


def _carry_on(root: Path, id_: str, branch: str, into: str):
    """Rebase in progress on this branch: stage what the Agent resolved and continue, stopping again at the next conflict."""
    while rebasing(root) == branch:
        files = _conflicted(root)
        if left := [f for f in files if (root / f).is_file() and MARKER.search((root / f).read_text(errors="replace"))]:
            die(f"these files in {root} still have conflict markers: {', '.join(left)}\n"
                f"  Resolve them (edit them only), then run ./loom enter {id_} again; or ./loom enter {id_} --abort")
        if files:
            git("add", "-A", "--", *files, cwd=root)
        nothing = git("diff", "--cached", "--quiet", cwd=root, check=False).returncode == 0
        r = _rebase(root, "--skip" if nothing else "--continue")
        if r.returncode != 0 and rebasing(root) == branch:
            if now := _conflicted(root):
                _stop(root, id_, branch, into, now)
            die(f"the rebase of {branch} onto {into} didn't go on:\n{(r.stderr or r.stdout).strip()}")


def _abort(reg: Registry, d: Doc):
    branch = branch_name(d)
    wt = located(reg.root, branch)
    if not wt or rebasing(wt) != branch:
        die(f"nothing to give up: {d.id} isn't in the middle of being entered")
    r = _rebase(wt, "--abort")
    if r.returncode != 0:
        die(f"the rebase of {branch} couldn't be given up:\n{(r.stderr or r.stdout).strip()}")
    print(f"{d.id}: {branch} restored as it was, in {wt}")


def cmd_enter(reg: Registry, a):
    if not is_git(reg.root):
        die("entering a deliverable needs a git repository")
    reg.ledger.refresh()
    d = Pipeline(reg).get(a.id)
    if not owns_branch(reg, d):
        die(f"{d.kind} has no branch of its own (its kind declares no merge): nothing to enter")
    if a.abort:
        return _abort(reg, d)
    enter(reg, d)


def _rules(reg: Registry, root: Path):
    """The workspace carries the project's rules as its main checkout does: jitr applies a profile by the session's directory, and the
    workspace's own profile is this machine's state, not the repository's, so it is attached here — only when the main checkout has one."""
    if (main_worktree(reg.root) / ".jitr" / "profile.yaml").is_file() and root.resolve() != main_worktree(reg.root).resolve():
        jitr_setup(root)


def enter(reg: Registry, d: Doc) -> Path:
    """Locate or create d's workspace and bring its branch up to date with main there; returns the workspace. Dies (having created or moved nothing
    of anyone's work, or stopped at a conflict) when it can't. Taking an order calls it too; the caller's checkout is never switched."""
    branch, into = branch_name(d), trunk(reg, d)
    root, created = workspace(reg, d)
    if rebasing(root) == branch:
        _carry_on(root, d.id, branch, into)
    elif git("merge-base", "--is-ancestor", into, branch, cwd=root, check=False).returncode != 0:
        if dirty := git("status", "--porcelain", "--untracked-files=no", cwd=root).stdout.splitlines():
            die(f"entering {d.id} brings {branch} up to date with {into}, which needs its workspace {root} clean; uncommitted changes there: "
                f"{', '.join(l[3:] for l in dirty[:5])}. Commit or put them away first")
        r = _rebase(root, into, branch)
        if r.returncode != 0:
            if rebasing(root) == branch and (files := _conflicted(root)):
                _stop(root, d.id, branch, into, files)
            die(f"the rebase of {branch} onto {into} didn't succeed:\n{(r.stderr or r.stdout).strip()}")
    ready(reg, d, root)
    _rules(reg, root)
    fetch_work(reg, d)
    new = created and git("rev-parse", branch, cwd=root).stdout == git("rev-parse", into, cwd=root).stdout
    print(f"{d.id}: workspace {root} on {branch}, {'new from' if new else 'up to date with'} {into}")
    return root
