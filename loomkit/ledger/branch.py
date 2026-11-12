"""Shared ledger: a separate branch holding the deliverables; every write is a commit with an identity."""
from __future__ import annotations

import contextlib
import fcntl
import os
import subprocess
from pathlib import Path

from .base import LOOM_DIR, die, git, is_git, main_worktree
from .harness import adapter_files, load_adapter


def actor() -> str:
    return os.environ.get("LOOM_ACTOR") or subprocess.run(
        ["git", "config", "user.name"], capture_output=True, text=True).stdout.strip() or "unknown"


def detect_harness() -> str:
    """Which harness is running loom: LOOM_HARNESS if set explicitly, otherwise detected from the environment variables each adapter declares (see ledger/harness.py)."""
    if v := os.environ.get("LOOM_HARNESS", "").strip():
        return v
    for name, f in adapter_files(LOOM_DIR).items():
        if any(os.environ.get(k) for k in getattr(load_adapter(f), "DETECT", [])):
            return name
    return "unknown"


def detect_session() -> str:
    """ID of the current session: LOOM_SESSION if set explicitly, otherwise the environment variable declared by the adapter of the running harness. Empty string if unavailable."""
    if v := os.environ.get("LOOM_SESSION", "").strip():
        return v
    f = adapter_files(LOOM_DIR).get(detect_harness())
    key = getattr(load_adapter(f), "SESSION", "") if f else ""
    return os.environ.get(key, "").strip() if key else ""


def source_of_judgment() -> str:
    """Where the human judgment in this write came from: made by hand on Loom's page, or said in conversation and stated by an Agent on their behalf."""
    if os.environ.get("LOOM_BY_HAND", "").strip():
        return "by hand"
    return "by proxy" if os.environ.get("LOOM_GATE_BY", "").strip() else ""


def identity_trailers() -> list[str]:
    """Identity carried automatically by ledger commits: the author is the git user; harness and session ID are detected, the Agent name comes from LOOM_AGENT (recorded if present). Never from the Agent's own claim."""
    out = [f"Loom-Harness: {detect_harness()}"]
    if session := detect_session():
        out.append(f"Loom-Session: {session}")
    if agent := os.environ.get("LOOM_AGENT", "").strip():
        out.append(f"Loom-Agent: {agent}")
    if proxy := os.environ.get("LOOM_GATE_BY", "").strip():
        out.append(f"Loom-Gate-By: {proxy}")
    if source := source_of_judgment():
        out.append(f"Loom-Source: {source}")
    return out


class Ledger:
    """Shared ledger: pipeline/ deliverables are stored on a separate orphan branch, checked out to .ledger/ in the main worktree.

    every code branch, every worktree and every Agent share the same ledger; every write is a commit (an audit record),
    With a remote configured it pulls --rebase / pushes automatically; a rejected push means someone changed it at the same time, so the command is replayed and retried —
    So `loom claim` is atomic across machines too. Without [ledger] branch configured, it falls back to reading and writing the workspace directly.
    """

    def __init__(self, root: Path, cfg: dict):
        self.root = root
        self.branch = cfg.get("branch", "")
        self.remote = cfg.get("remote", "origin")
        self.push = cfg.get("push", True)
        self.enabled = bool(self.branch) and is_git(root)
        self.path = main_worktree(root) / ".ledger" if self.enabled else root
        self.before_write = None        # called before every write (already pulled to the latest): checks the order token (ledger/orders.py)

    def _online(self) -> bool:
        return self.push and git("remote", "get-url", self.remote, cwd=self.root, check=False).returncode == 0

    def _remote_has_branch(self) -> bool:
        r = git("ls-remote", "--heads", self.remote, self.branch, cwd=self.root, check=False)
        return r.returncode == 0 and bool(r.stdout.strip())

    def ensure(self):
        if not self.enabled or (self.path / ".git").exists():
            return
        local = git("rev-parse", "--verify", "-q", f"refs/heads/{self.branch}", cwd=self.root, check=False).returncode == 0
        created = False
        if not local and self._online() and self._remote_has_branch():
            git("fetch", "-q", self.remote, f"{self.branch}:{self.branch}", cwd=self.root)
        elif not local:
            tree = subprocess.run(["git", "hash-object", "-t", "tree", "-w", "--stdin"], cwd=self.root,
                                  input="", capture_output=True, text=True).stdout.strip()
            sha = git("commit-tree", tree, "-m", "loom: initialize the shared ledger", cwd=self.root).stdout.strip()
            git("branch", self.branch, sha, cwd=self.root)
            created = True
        git("worktree", "add", "-q", str(self.path), self.branch, cwd=self.root)
        if created and self._online():
            git("push", "-q", "-u", self.remote, self.branch, cwd=self.path, check=False)
        print(f"shared ledger ready: {self.path} (branch {self.branch})")

    @contextlib.contextmanager
    def _lock(self):
        common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=self.root).stdout.strip())
        with open(common / "loom-ledger.lock", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)

    def _commit(self, msg: str, allow_empty=False) -> bool:
        git("add", "-A", cwd=self.path)
        if not allow_empty and git("diff", "--cached", "--quiet", cwd=self.path, check=False).returncode == 0:
            return False
        git("commit", "-q", *(["--allow-empty"] if allow_empty else []), "-m", msg,
            "-m", "\n".join(identity_trailers()), cwd=self.path)
        return True

    def _pull(self):
        if self._remote_has_branch():
            r = git("pull", "-q", "--rebase", self.remote, self.branch, cwd=self.path, check=False)
            if r.returncode != 0:
                die(f"ledger sync conflict; resolve it in {self.path} (git status) and try again:\n{r.stderr.strip()}")

    def write(self, fn, msg: str):
        """Run fn in a ledger transaction: save manual edits and pull the latest first, then commit and push; replay if the push is rejected."""
        guard = self.before_write or (lambda: None)
        if not self.enabled:
            guard()
            return fn()
        self.ensure()
        with self._lock():
            self._commit(f"[loom] manual edit ({actor()})")
            for _ in range(3):
                online = self._online()
                if online:
                    self._pull()
                guard()
                result = fn()
                committed = self._commit(f"[loom] {msg} ({actor()})")
                if not (online and committed):
                    return result
                if git("push", "-q", self.remote, f"HEAD:{self.branch}", cwd=self.path, check=False).returncode == 0:
                    return result
                print("Ledger push rejected (someone changed it at the same time); pulling again and replaying…")
                git("reset", "-q", "--hard", "HEAD~1", cwd=self.path)
            die("the ledger failed to push several times; try again later")

    def mark(self, msg: str) -> bool:
        """Record an empty commit on the ledger (such as the end-of-session checkpoint) as a time anchor for later queries."""
        if not self.enabled or not (self.path / ".git").exists():
            return False
        with self._lock():
            self._commit(f"[loom] manual edit ({actor()})")
            self._commit(f"[loom] {msg} ({actor()})", allow_empty=True)
            if self._online():
                git("push", "-q", self.remote, f"HEAD:{self.branch}", cwd=self.path, check=False)
        return True

    def refresh(self):
        """Before reading: save manual edits and try to pull the latest (silently skipped when offline)."""
        if not self.enabled:
            return
        if not (self.path / ".git").exists():
            local = git("rev-parse", "--verify", "-q", f"refs/heads/{self.branch}", cwd=self.root, check=False)
            if local.returncode != 0 and not (self._online() and self._remote_has_branch()):
                return  # no ledger yet: reads don't create it; the first write does
            self.ensure()
        with self._lock():
            self._commit(f"[loom] manual edit ({actor()})")
            if self._online() and self._remote_has_branch():
                if git("pull", "-q", "--rebase", self.remote, self.branch, cwd=self.path, check=False).returncode == 0:
                    git("push", "-q", self.remote, f"HEAD:{self.branch}", cwd=self.path, check=False)
