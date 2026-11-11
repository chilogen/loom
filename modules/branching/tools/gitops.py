"""git operations shared by the branching module: remote sync, temporary checkout, merge and push, branch deletion, verify."""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import loom

ROOT = Path(os.environ["LOOM_ROOT"])
CFG = {k[9:].lower(): v for k, v in os.environ.items() if k.startswith("LOOM_CFG_")}
MAIN = CFG.get("main", "main")
REMOTE = CFG.get("remote", "origin")
WT_DIR = CFG.get("worktrees", ".worktrees")


def die(msg):
    sys.exit(f"loom: {msg}")


def git(*args, cwd=ROOT, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        die(f"git {' '.join(args)} failed:\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def exists(b):
    return subprocess.run(["git", "rev-parse", "--verify", "-q", f"refs/heads/{b}"], cwd=ROOT,
                          capture_output=True).returncode == 0


def loom_cli(*args, check=True):
    r = subprocess.run([sys.executable, str(Path(os.environ["LOOM_HOME"]) / "loom.py"), "--root", str(ROOT), *args])
    if check and r.returncode != 0:
        sys.exit(r.returncode)
    return r.returncode


def pipeline():
    return loom.Pipeline(loom.Registry(ROOT))


def worktrees() -> dict[str, Path]:
    out, path = {}, None
    for line in git("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            path = Path(line[9:])
        elif line.startswith("branch refs/heads/"):
            out[line[18:]] = path
    return out


def main_top() -> Path:
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")).parent


def behind(target, source) -> int:
    """How many commits on source are not yet in target."""
    return int(git("rev-list", "--count", f"{target}..{source}"))


def online() -> bool:
    return CFG.get("push", "True") not in ("False", "false", "0") and \
        subprocess.run(["git", "remote", "get-url", REMOTE], cwd=ROOT, capture_output=True).returncode == 0


def remote_ref(b) -> bool:
    return subprocess.run(["git", "rev-parse", "--verify", "-q", f"refs/remotes/{REMOTE}/{b}"], cwd=ROOT,
                          capture_output=True).returncode == 0


def fetch():
    if online():
        git("fetch", "-q", "--prune", REMOTE)


def fast_forward(b):
    """Fast-forward when the local branch is behind the remote (a precondition for several machines and several Agents working together)."""
    if not (online() and remote_ref(b)):
        return
    if not exists(b):
        git("branch", "--track", b, f"{REMOTE}/{b}")
        return
    if subprocess.run(["git", "merge-base", "--is-ancestor", b, f"{REMOTE}/{b}"], cwd=ROOT).returncode != 0:
        return  # local ahead or diverged: keep local, handled at push time
    wt = worktrees().get(b)
    if wt:
        git("merge", "-q", "--ff-only", f"{REMOTE}/{b}", cwd=wt)
    else:
        git("branch", "-f", b, f"{REMOTE}/{b}")


def push(*refs):
    if online():
        return subprocess.run(["git", "push", "-q", REMOTE, *refs], cwd=ROOT, capture_output=True).returncode == 0
    return True


class Checkout:
    """Get branch's worktree: use the existing worktree if checked out, otherwise create a temporary one."""

    def __init__(self, branch):
        self.branch, self.tmp = branch, None

    def __enter__(self) -> Path:
        wt = worktrees().get(self.branch)
        if wt:
            return wt
        self.tmp = Path(tempfile.mkdtemp(prefix="loom-"))
        git("worktree", "add", "-q", str(self.tmp), self.branch)
        return self.tmp

    def __exit__(self, *_):
        if self.tmp:
            git("worktree", "remove", "--force", str(self.tmp))


def merge(target: str, source: str, msg: str):
    """Merge source into target with --no-ff and push; if the push is rejected (someone merged first), redo once on top of the remote."""
    fetch()
    fast_forward(target)
    if behind(target, source) == 0:
        print(f"  = {source} is already in {target}")
        return
    with Checkout(target) as wt:
        if git("status", "--porcelain", "--untracked-files=no", cwd=wt):
            die(f"the worktree {wt} of {target} has uncommitted changes; can't merge")
        for attempt in range(2):
            r = subprocess.run(["git", "merge", "--no-ff", "-q", "-m", msg, source], cwd=wt, capture_output=True, text=True)
            if r.returncode != 0:
                subprocess.run(["git", "merge", "--abort"], cwd=wt, capture_output=True)
                die(f"merging {source} → {target} has conflicts; aborted.\n"
                    f"  first run `git merge {target}` on {source}, resolve the conflicts and commit, then retry.")
            if push(target):
                break
            if attempt == 1:
                die(f"pushing {target} failed; try again later")
            print(f"  {target} push rejected (new commits on the remote); redoing the merge on top of the remote…")
            fetch()
            git("reset", "-q", "--hard", f"{REMOTE}/{target}", cwd=wt)
    print(f"  ✓ {source} → {target}")


def merge_squash(target: str, source: str, msg: str) -> bool:
    """Squash all changes on source into one commit on target and push; if the push is rejected, redo once on top of the remote. Returns False when there is nothing to merge.
    Commit as often as you like during development; once merged, one task is one commit: tracing back from a line of code lands on this task."""
    fetch()
    fast_forward(target)
    with Checkout(target) as wt:
        if git("status", "--porcelain", "--untracked-files=no", cwd=wt):
            die(f"the worktree {wt} of {target} has uncommitted changes; can't merge")
        for attempt in range(2):
            r = subprocess.run(["git", "merge", "--squash", "-q", source], cwd=wt, capture_output=True, text=True)
            if r.returncode != 0:
                git("reset", "-q", "--hard", "HEAD", cwd=wt)
                die(f"merging {source} → {target} has conflicts; aborted.\n"
                    f"  first run `git merge {target}` on {source}, resolve the conflicts and commit, then retry.")
            if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=wt).returncode == 0:
                print(f"  = {source}'s changes are already in {target}")
                return False
            git("commit", "-q", "-m", msg, cwd=wt)
            if push(target):
                break
            if attempt == 1:
                die(f"pushing {target} failed; try again later")
            print(f"  {target} push rejected (new commits on the remote); redoing the merge on top of the remote…")
            fetch()
            git("reset", "-q", "--hard", f"{REMOTE}/{target}", cwd=wt)
    print(f"  ✓ {source} → {target} (one commit)")
    return True


def delete_branch(b, fallback=MAIN):
    if git("rev-parse", "--abbrev-ref", "HEAD") == b and fallback not in worktrees():
        git("checkout", "-q", fallback)
        print(f"  switched to {fallback}")
    wt = worktrees().get(b)
    if wt and wt != Path(git("rev-parse", "--show-toplevel")):
        if git("status", "--porcelain", cwd=wt):
            print(f"  ! kept worktree {wt} (has uncommitted content)")
            return
        git("worktree", "remove", str(wt))
    if git("rev-parse", "--abbrev-ref", "HEAD") == b:
        print(f"  ! currently on {b}, not deleted; after switching branches you can git branch -d {b} by hand")
        return
    git("branch", "-D", b)
    if online() and remote_ref(b):
        push("--delete", b)


def verify(branch):
    cmd = CFG.get("verify", "").strip()
    if not cmd:
        return
    with Checkout(branch) as wt:
        print(f"  ↳ verify: {cmd}")
        if subprocess.run(cmd, shell=True, cwd=wt).returncode != 0:
            die("verify didn't pass; refusing to merge")




def current_branch(cwd) -> str:
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""
