"""./loom enter <ID> [--abort]: go to the deliverable's own branch (ledger/own_branch.py) and bring it up to date with main.

No branch yet: create it from main and switch to it; uncommitted changes come along. A branch already there: switch to it and rebase it onto main (needs a clean workspace).
loom runs every git step; the Agent only edits files. On a conflict it stops, names the files and says to run the same command again, which stages them
and carries the rebase on, until the branch sits on main. --abort returns to where it was before entering. Entering doesn't claim and doesn't change status.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from ..ledger.base import die, git, is_git
from ..ledger.document import Doc
from ..ledger.own_branch import branch_name, current_branch, elsewhere, exists, owns_branch, trunk
from ..ledger.pipeline import Pipeline
from ..ledger.registry import Registry

MARKER = re.compile(r"^(<{7}|>{7})( |$)", re.M)


def _git_path(root: Path, name: str) -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-path", name, cwd=root).stdout.strip())


def _rebasing(root: Path) -> str:
    """The branch whose rebase is in progress here; empty if none."""
    for d in ("rebase-merge", "rebase-apply"):
        f = _git_path(root, d) / "head-name"
        if f.is_file():
            return f.read_text().strip().removeprefix("refs/heads/")
    return ""


def _conflicted(root: Path) -> list[str]:
    return [l for l in git("diff", "--name-only", "--diff-filter=U", cwd=root).stdout.splitlines() if l]


def _rebase(root: Path, *args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "rebase", *args], cwd=root, capture_output=True, text=True,
                          env={**os.environ, "GIT_EDITOR": "true"})


def _stop(id_: str, branch: str, into: str, files: list[str]):
    die(f"bringing {branch} up to date with {into} stopped on conflicts in: {', '.join(files)}\n"
        f"  Resolve these files (edit them only, no git commands), then run ./loom enter {id_} again: loom carries the rebase on.\n"
        f"  To give up and go back to where you were: ./loom enter {id_} --abort")


def _carry_on(root: Path, id_: str, branch: str, into: str, state: Path):
    """Rebase in progress on this branch: stage what the Agent resolved and continue, stopping again at the next conflict."""
    while _rebasing(root) == branch:
        files = _conflicted(root)
        if left := [f for f in files if (root / f).is_file() and MARKER.search((root / f).read_text(errors="replace"))]:
            die(f"these files still have conflict markers: {', '.join(left)}\n"
                f"  Resolve them (edit them only), then run ./loom enter {id_} again; or ./loom enter {id_} --abort")
        if files:
            git("add", "-A", "--", *files, cwd=root)
        nothing = git("diff", "--cached", "--quiet", cwd=root, check=False).returncode == 0
        r = _rebase(root, "--skip" if nothing else "--continue")
        if r.returncode != 0 and _rebasing(root) == branch:
            if now := _conflicted(root):
                _stop(id_, branch, into, now)
            die(f"the rebase of {branch} onto {into} didn't go on:\n{(r.stderr or r.stdout).strip()}")
    state.unlink(missing_ok=True)


def _abort(root: Path, id_: str, branch: str, state: Path):
    if not state.is_file() and _rebasing(root) != branch:
        die(f"nothing to give up: {id_} isn't in the middle of being entered")
    if _rebasing(root) == branch:
        r = _rebase(root, "--abort")
        if r.returncode != 0:
            die(f"the rebase of {branch} couldn't be given up:\n{(r.stderr or r.stdout).strip()}")
    if state.is_file():
        back = json.loads(state.read_text()).get("from", "")
        if back and back != current_branch(root):
            git("switch", "-q", *(["--detach"] if not exists(root, back) else []), back, cwd=root)
        state.unlink()
    print(f"{id_}: back to {current_branch(root) or 'a detached HEAD'}, {branch} unchanged")


def cmd_enter(reg: Registry, a):
    if not is_git(reg.root):
        die("entering a deliverable needs a git repository")
    reg.ledger.refresh()
    d = Pipeline(reg).get(a.id)
    if not owns_branch(reg, d):
        die(f"{d.kind} has no branch of its own (its kind declares no merge): nothing to enter")
    if a.abort:
        return _abort(reg.root, d.id, branch_name(d), _git_path(reg.root, f"loom-enter-{d.id}.json"))
    enter(reg, d)


def enter(reg: Registry, d: Doc):
    """Put this workspace on d's own branch, up to date with main; dies (having moved nothing, or stopped at a conflict) when it can't. Taking an order calls it too."""
    root = reg.root
    branch, into = branch_name(d), trunk(reg, d)
    state = _git_path(root, f"loom-enter-{d.id}.json")
    if _rebasing(root) == branch:
        _carry_on(root, d.id, branch, into, state)
        print(f"{d.id}: on {branch}, up to date with {into}")
        return
    if other := _rebasing(root):
        die(f"a rebase of {other} is in progress in this workspace: finish or give up entering that first")
    if wt := elsewhere(root, branch):
        die(f"{d.id} is checked out in {wt}: one deliverable lives in one workspace, work on it there")
    if not exists(root, into):
        die(f"{into} doesn't exist: there's nothing to branch {branch} from")
    if not exists(root, branch):
        r = git("switch", "-q", "-c", branch, into, cwd=root, check=False)
        if r.returncode != 0:
            die(f"couldn't create {branch} from {into}:\n{(r.stderr or r.stdout).strip()}")
        print(f"{d.id}: on {branch}, new from {into} (uncommitted changes came along)")
        return
    if dirty := git("status", "--porcelain", "--untracked-files=no", cwd=root).stdout.splitlines():
        die(f"entering {d.id} brings {branch} up to date with {into}, which needs a clean workspace; uncommitted changes: "
            f"{', '.join(l[3:] for l in dirty[:5])}. Commit or put them away first")
    state.write_text(json.dumps({"from": current_branch(root) or git("rev-parse", "HEAD", cwd=root).stdout.strip()}))
    r = _rebase(root, into, branch)
    if r.returncode != 0:
        if _rebasing(root) == branch and (files := _conflicted(root)):
            _stop(d.id, branch, into, files)
        die(f"the rebase of {branch} onto {into} didn't succeed:\n{(r.stderr or r.stdout).strip()}")
    state.unlink(missing_ok=True)
    print(f"{d.id}: on {branch}, up to date with {into}")
