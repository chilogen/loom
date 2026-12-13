"""Shared ledger: one history under refs/loom/ in git, nobody's branch, written only by ./loom.

A write means running this command on the ledger's latest state to produce a commit; both local and remote accept only commits whose parent is the latest state,
A rejection means someone wrote first, so re-run on the new latest state. Hence history is a straight line, with no merge commits.
Every commit says what it did with trailers (Loom-Id, Loom-Event and the details of that kind of event), and commit messages hold only English and identifiers.

Commands read and write a private checkout of the ledger inside the git directory (<git dir>/loom/<name>/), reset to the ledger's latest state before every write;
What humans browse is .ledger/ in the main worktree: a read-only snapshot, with the commit it was exported from written in its README.md; ./loom never reads it.
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import os
import subprocess
import sys
from pathlib import Path

from .base import die, git, is_git, main_worktree
from .identity import (
    REPLAY_ENV,  # noqa: F401
    actor,  # noqa: F401
    commit_message,
    date_text,  # noqa: F401
    detect_session,  # noqa: F401
    judged_by,  # noqa: F401
    posting_source,  # noqa: F401
    replaying,  # noqa: F401
    source_of_judgment,  # noqa: F401
)
from .replay import original_blob, replay_commits
from .snapshot import SNAPSHOT_README, drop_snapshot as _drop_snapshot, export_snapshot  # noqa: F401

REF_PREFIX = "refs/loom/"
RANK = {"gate": 4, "command": 3, "status": 2}


class Ledger:
    """Shared ledger. When [ledger] ref is not configured or this is not a git repository, deliverables are read and written directly in the workspace."""

    def __init__(self, root: Path, cfg: dict):
        self.root = root
        self.name = str(cfg.get("ref") or "")
        self.remote = cfg.get("remote", "origin")
        self.push = cfg.get("push", True)
        self.enabled = bool(self.name) and is_git(root)
        self.ref = REF_PREFIX + self.name
        self.before_write = None        # called before every write (already on the latest state): checks the order token (ledger/orders.py)
        self.notes: list[dict] = []     # what this write did: the command and the deliverables it touched are recorded, written as the commit's title and trailers
        self.command: dict | None = json.loads(os.environ["LOOM_COMMAND"]) if os.environ.get("LOOM_COMMAND") else None
        if not self.enabled:
            self.path = root
            return
        common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root).stdout.strip())
        self.common = common
        self.state = common / "loom"
        self.path = self.state / self.name                      # private checkout: commands read and write here
        self.index = self.state / f"{self.name}.index"
        self.marker = self.state / f"{self.name}.head"          # which ledger commit the private checkout corresponds to
        self.snapshot = main_worktree(root) / ".ledger"          # read-only snapshot for humans to browse
        if self._expanded() != self.head():                      # the ledger moved (written by another worktree, pulled down): the checkout catches up
            with self._lock():
                if self._expanded() != self.head():
                    self._expand(self.head())

    # ---------------------------------------------------------------- git
    def _env(self) -> dict:
        return dict(os.environ, GIT_DIR=str(self.common), GIT_WORK_TREE=str(self.path), GIT_INDEX_FILE=str(self.index))

    def _git(self, *args, check=True, input_=None, env=None) -> subprocess.CompletedProcess:
        r = subprocess.run(["git", *args], cwd=self.path if self.path.is_dir() else self.root,
                           env=env or self._env(), capture_output=True, text=input_ is None or isinstance(input_, str),
                           input=input_)
        if check and r.returncode != 0:
            die(f"git {' '.join(args)} failed:\n{(r.stderr or r.stdout).strip()}")
        return r

    def head(self) -> str:
        """The ledger's latest commit; empty string if there is no ledger yet."""
        if not self.enabled:
            return ""
        r = git("rev-parse", "-q", "--verify", f"{self.ref}^{{commit}}", cwd=self.root, check=False)
        return r.stdout.strip() if r.returncode == 0 else ""

    def _expanded(self) -> str:
        return self.marker.read_text().strip() if self.marker.is_file() and self.path.is_dir() else "-"

    def _expand(self, commit: str):
        """Reset the private checkout to how commit looks (empty if there is no commit): changes left by a command that failed midway are discarded too."""
        self.path.mkdir(parents=True, exist_ok=True)
        if commit:
            self._git("read-tree", "--reset", "-u", commit)
            self._git("checkout-index", "-a", "-f")
        else:
            self._git("read-tree", "--empty")
        self._git("clean", "-fdxq")
        self.marker.write_text(commit + "\n")

    @contextlib.contextmanager
    def _lock(self):
        self.state.mkdir(parents=True, exist_ok=True)
        if os.environ.get("LOOM_REPLAYING") == str(self.common):   # a replayed command: the lock is held by the process that started it
            yield
            return
        with open(self.common / "loom-ledger.lock", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)

    def _has_remote(self) -> bool:
        if os.environ.get("LOOM_REPLAYING") == str(self.common):   # replay writes only locally; pushing is done by the process that started it
            return False
        return git("remote", "get-url", self.remote, cwd=self.root, check=False).returncode == 0

    def _online(self) -> bool:
        return bool(self.push) and self._has_remote()

    def _remote_head(self) -> str | None:
        r = git("ls-remote", self.remote, self.ref, cwd=self.root, check=False)
        if r.returncode != 0:
            return None
        return r.stdout.split()[0] if r.stdout.strip() else ""

    def _ancestor(self, a: str, b: str) -> bool:
        return git("merge-base", "--is-ancestor", a, b, cwd=self.root, check=False).returncode == 0

    def _catch_up(self) -> str | None:
        """Fetch the remote ledger: fast-forward if behind, or replay local writes not yet pushed on top of remote."""
        for _ in range(5):
            remote = self._remote_head()
            local = self.head()
            if not remote or remote == local:
                return remote
            if git("fetch", "-q", self.remote, self.ref, cwd=self.root, check=False).returncode != 0:
                return None
            if not local or self._ancestor(local, remote):
                git("update-ref", self.ref, remote, *([local] if local else []), cwd=self.root)
                return remote
            if self._ancestor(remote, local):
                return remote
            replay_commits(self, remote, local)
            if self.head() == remote or self._push(self.head()):
                return self.head()
        die("the ledger failed to sync several times (the remote keeps getting new writes); try again later")

    def original(self, path: str) -> bytes | None:
        return original_blob(self, path)

    def _push(self, commit: str) -> bool:
        return git("push", "-q", self.remote, f"{commit}:{self.ref}", cwd=self.root, check=False).returncode == 0

    # ---------------------------------------------------------------- create
    def ensure(self, quiet=False):
        """No ledger here yet: fetch it if the remote has one, otherwise create an empty one (the first commit)."""
        if not self.enabled:
            return
        if self.head():
            if not self.snapshot.is_dir():
                self.export()
            return
        with self._lock():
            if self._has_remote() and self._catch_up():
                pass
            elif not self.head():
                tree = subprocess.run(["git", "hash-object", "-t", "tree", "-w", "--stdin"], cwd=self.root, input="",
                                      capture_output=True, text=True).stdout.strip()
                sha = git("commit-tree", tree, "-m", "init ledger", "-m", "Loom-Event: init", cwd=self.root).stdout.strip()
                git("update-ref", self.ref, sha, "", cwd=self.root)
                if self._online():
                    self._push(sha)
            self._expand(self.head())
            self.export()
        if not quiet:
            print(f"shared ledger ready: {self.ref} (read-only snapshot at {self.snapshot})")

    # ---------------------------------------------------------------- write
    def note(self, event: str, id_: str = "", what: str = "", rank: int = 1, **details):
        self.notes.append({"event": event, "id": id_, "what": what, "rank": rank, "details": details})

    def message(self) -> str:
        return commit_message(self.notes, self.command)

    def _commit(self, parent: str) -> str:
        self._git("add", "-A")
        tree = self._git("write-tree").stdout.strip()
        if parent and tree == git("rev-parse", f"{parent}^{{tree}}", cwd=self.root).stdout.strip():
            return ""
        sha = subprocess.run(["git", "commit-tree", tree, *(["-p", parent] if parent else []), "-F", "-"],
                             cwd=self.root, input=self.message(), capture_output=True, text=True)
        if sha.returncode != 0:
            die(f"ledger commit failed:\n{sha.stderr.strip()}")
        new = sha.stdout.strip()
        git("update-ref", self.ref, new, parent, cwd=self.root)
        self.marker.write_text(new + "\n")
        return new

    def write(self, fn, event: str = "", id_: str = "", what: str = "", atomic: bool = False, **details):
        """Run fn on the ledger's latest state to produce a commit; if the push is rejected, run it again on the new latest state.
        When atomic=False (default), changes saved before die() are still posted ("other fields saved").
        When atomic=True, any failure discards all ledger edits without committing or pushing."""
        guard = self.before_write or (lambda: None)
        self.notes = []
        if not self.enabled:
            guard()
            return fn()
        self.ensure(quiet=True)
        with self._lock():
            try:
                for _ in range(5):
                    online = self._online() and self._catch_up() is not None
                    parent = self.head()
                    self._expand(parent)
                    self.notes = []
                    if event:
                        self.note(event, id_, what, rank=RANK["command"], **details)
                    failed = None
                    os.environ["LOOM_LEDGER_WRITING"] = str(self.common)
                    try:
                        guard()
                        result = fn()
                    except BaseException as x:
                        if not isinstance(x, SystemExit) and not atomic:
                            raise
                        failed, result = x, None
                    finally:
                        os.environ.pop("LOOM_LEDGER_WRITING", None)
                    if failed and atomic:
                        self._expand(parent)
                        raise failed
                    new = self._commit(parent)
                    if new and online and not self._push(new):
                        if self._remote_head() is None:
                            print("Can't reach the remote: this write is recorded in the local ledger first, and pushed on ./loom ledger sync", file=sys.stderr)
                        else:
                            print("Ledger push rejected (someone wrote first); re-running on the latest ledger…", file=sys.stderr)
                            git("update-ref", self.ref, parent, new, cwd=self.root)
                            continue
                    if failed:
                        raise failed
                    return result
                die("the ledger failed to push several times; try again later")
            finally:
                if self._expanded() != self.head():
                    self._expand(self.head())
                self.export()

    def published(self) -> str:
        if not self.enabled:
            return ""
        with self._lock():
            if self._online():
                remote = self._catch_up()
                if self.head() and remote != self.head() and (remote is None or not self._push(self.head())):
                    die("the ledger can't be pushed to the remote: pointers on main must point to ledger commits everyone can fetch. Make the ledger pushable first (./loom ledger sync), then merge")
        return self.head()

    def sessions(self, id_: str) -> list[str]:
        if not self.head():
            return []
        out = git("log", "--reverse", "--format=%(trailers:key=Loom-Id,valueonly,separator=%x1f)%x1d"
                  "%(trailers:key=Loom-Session,valueonly,separator=%x1f)%x1e", self.ref, cwd=self.root).stdout
        found: list[str] = []
        for rec in out.split("\x1e"):
            ids, _, sessions = rec.strip("\n").partition("\x1d")
            if id_ in ids.split("\x1f"):
                found += [s for s in sessions.split("\x1f") if s and s not in found]
        return found

    def refresh(self):
        if not self.enabled:
            return
        if not self.head() and not (self._has_remote() and self._remote_head()):
            return
        if os.environ.get("LOOM_LEDGER_WRITING") == str(self.common):
            return
        with self._lock():
            if self._online():
                remote = self._catch_up()
                if remote is not None and self.head() and remote != self.head():
                    self._push(self.head())
            elif not self.head():
                self._catch_up()
            if self._expanded() != self.head():
                self._expand(self.head())
            self.export()

    def export(self):
        export_snapshot(self)

    def drop_snapshot(self):
        _drop_snapshot(self)
