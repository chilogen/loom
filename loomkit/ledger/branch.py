"""Shared ledger: one history under refs/loom/ in git, nobody's branch, written only by ./loom.

A write means running this command on the ledger's latest state to produce a commit; both local and remote accept only commits whose parent is the latest state,
A rejection means someone wrote first, so re-run on the new latest state. Hence history is a straight line, with no merge commits.
Every commit says what it did with trailers (Loom-Id, Loom-Event and the details of that kind of event), and commit messages hold only English and identifiers.

Commands read and write a private checkout of the ledger inside the git directory (<git dir>/loom/<name>/), reset to the ledger's latest state before every write;
What humans browse is .ledger/ in the main worktree: a read-only snapshot, with the commit it was exported from written in its README.md; ./loom never reads it.

The local ledger may temporarily run ahead of the remote (offline, or not yet synced). Every commit records the command that produced it (Loom-Command, and what it read:
stdin and the environment affecting it: Loom-Input, Loom-Env); on sync, local commits not yet pushed are re-run by their recorded commands on the remote's latest state
re-run in order, keeping the original author and time. A re-run that fails isn't posted, and the person who made that write is told (_replay).
"""
from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from .base import LOOM_DIR, die, git, is_git, main_worktree
from .harness import adapter_files, load_adapter


REF_PREFIX = "refs/loom/"


SNAPSHOT_README = "README.md"     # the snapshot's own notes: which ledger commit it was exported from; a file of the same name at the ledger root isn't exported


# The event vocabulary belongs to the engine (design/two-histories.md "A ledger commit can say what it did").
# One write may touch several kinds of events (creating also writes back the source entry, claiming also changes status); the trailers record only one kind:
# The human's judgment (gate) matters most; next, the thing the command itself did; when a command only changes fields, record the status if it changed.
RANK = {"gate": 4, "command": 3, "status": 2}

# Environment to restore when re-running a command (recorded in Loom-Env); identity (harness, session, Agent, who judged) has its own trailers
REPLAY_ENV = ("LOOM_ORDER", "LOOM_ACTOR")


def replaying() -> bool:
    """This process is replaying a local write not yet pushed (started by Ledger._replay)."""
    return bool(os.environ.get("LOOM_REPLAYING"))


def actor() -> str:
    return os.environ.get("LOOM_ACTOR") or os.environ.get("GIT_AUTHOR_NAME") or subprocess.run(
        ["git", "config", "user.name"], capture_output=True, text=True).stdout.strip() or "unknown"


def detect_harness() -> str:
    """Which harness is running loom: LOOM_HARNESS if set explicitly, otherwise detected from the environment variables each adapter declares (see ledger/harness.py)."""
    if v := os.environ.get("LOOM_HARNESS", "").strip():
        return v
    detected = [name for name, f in adapter_files(LOOM_DIR).items()
                if any(os.environ.get(k, "").strip() for k in getattr(load_adapter(f), "DETECT", []))]
    return detected[0] if len(detected) == 1 else "unknown"


def detect_session() -> str:
    """ID of the current session: LOOM_SESSION if set explicitly, otherwise the environment variable declared by the adapter of the running harness. Empty string if unavailable."""
    if (v := os.environ.get("LOOM_SESSION", "").strip()) or replaying():
        return v                                        # on replay, only the session recorded by the original write is used; the replayer's isn't detected
    f = adapter_files(LOOM_DIR).get(detect_harness())
    key = getattr(load_adapter(f), "SESSION", "") if f else ""
    return os.environ.get(key, "").strip() if key else ""


def posting_source() -> dict[str, str]:
    """Available source of this write, independent of generated harness configuration."""
    source = {"harness": detect_harness()}
    if session := detect_session():
        source["session"] = session
    return source


def judged_by() -> str:
    """Who made the judgment in this write: by hand on Loom's page, or said in conversation and stated by an Agent on their behalf (LOOM_GATE_BY)."""
    return os.environ.get("LOOM_BY_HAND", "").strip() or os.environ.get("LOOM_GATE_BY", "").strip()


def source_of_judgment() -> str:
    """Where a human judgment came from: by-hand (the human made it on Loom's page), by-proxy (the human said it in conversation and an Agent stated it on their behalf)."""
    if os.environ.get("LOOM_BY_HAND", "").strip():
        return "by-hand"
    return "by-proxy" if os.environ.get("LOOM_GATE_BY", "").strip() else ""


def identity_trailers() -> list[str]:
    """Identity carried automatically by ledger commits: the author is the git user; harness and session ID are detected, the Agent name comes from LOOM_AGENT (recorded if present). Never from the Agent's own claim."""
    source = posting_source()
    out = [f"Loom-Harness: {source['harness']}"]
    if session := source.get("session"):
        out.append(f"Loom-Session: {session}")
    if agent := os.environ.get("LOOM_AGENT", "").strip():
        out.append(f"Loom-Agent: {agent}")
    if by := judged_by():
        out.append(f"Loom-Gate-By: {by}")
    if source := source_of_judgment():
        out.append(f"Loom-Source: {source}")
    return out


def date_text(raw: str) -> str:
    """git raw date ("1700000000 +0800") → human-readable time."""
    import datetime
    try:
        sec, tz = raw.split()
        off = (1 if tz[0] == "+" else -1) * (int(tz[1:3]) * 60 + int(tz[3:5]))
        return datetime.datetime.fromtimestamp(int(sec), datetime.timezone(datetime.timedelta(minutes=off))).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return raw


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def plain(s: str) -> str:
    """Commit messages hold only English and identifiers: other characters are replaced (the values are in this commit's diff)."""
    s = re.sub(r"[^\x20-\x7e]+", "?", str(s)).strip()
    return s or "?"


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
        # The command that produced this write: {"argv": [...], "stdin": "..."}, recorded in Loom-Command, used to replay after being offline.
        # ./loom's main fills in its own args; module command processes inherit them from LOOM_COMMAND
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
        """This machine keeps its ledger in step with the remote's, both ways. push = false only means "don't write to the remote":
        a ledger missing here is still fetched (ensure, refresh)."""
        return bool(self.push) and self._has_remote()

    def _remote_head(self) -> str | None:
        """Latest commit of the remote ledger: empty string if the remote has no ledger yet, None if the remote can't be reached (offline)."""
        r = git("ls-remote", self.remote, self.ref, cwd=self.root, check=False)
        if r.returncode != 0:
            return None
        return r.stdout.split()[0] if r.stdout.strip() else ""

    def _ancestor(self, a: str, b: str) -> bool:
        return git("merge-base", "--is-ancestor", a, b, cwd=self.root, check=False).returncode == 0

    def _catch_up(self) -> str | None:
        """Fetch the remote ledger: if the remote is ahead, fast-forward to it; if both sides moved, replay the local writes not yet pushed on top of the remote's latest state
        replay and push them up. Returns the remote commit (empty string if the remote has no ledger, None if it can't be reached); when local is still ahead of it, the caller pushes."""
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
            self._replay(remote, local)
            if self.head() == remote or self._push(self.head()):
                return self.head()
            # Push rejected: someone wrote again during the replay; replay once more on the new latest state
        die("the ledger failed to sync several times (the remote keeps getting new writes); try again later")

    # ---------------------------------------------------------------- replay
    def _trailers(self, commit: str) -> dict[str, str]:
        msg = git("log", "-1", "--format=%B", commit, cwd=self.root).stdout
        out: dict[str, str] = {}
        for line in msg.splitlines():
            if m := re.match(r"^(Loom-[A-Za-z-]+): (.*)$", line):
                out.setdefault(m[1], m[2])
        return out

    def original(self, path: str) -> bytes | None:
        """During replay: the content of path on the ledger in the write being replayed (for example an order's token must match the original). None when not replaying or the file doesn't exist."""
        c = os.environ.get("LOOM_REPLAY_OF", "")
        if not c or not self.enabled:
            return None
        r = subprocess.run(["git", "cat-file", "blob", f"{c}:{path}"], cwd=self.root, capture_output=True)
        return r.stdout if r.returncode == 0 else None

    def _replay(self, remote: str, local: str):
        """Local writes not yet pushed (remote..local): re-run each one's recorded command on remote in order, keeping the original author and time.
        Re-runs that fail aren't posted, and the person who made that write is told; deliverables created locally while offline that got a different ID on the remote have later commands follow the new ID."""
        pending = git("rev-list", "--reverse", f"{remote}..{local}", cwd=self.root).stdout.split()
        plans = []
        for c in pending:
            t = self._trailers(c)
            if "Loom-Command" not in t:
                die(f"the local ledger ({local[:12]}) and the remote's ({remote[:12]}) have diverged, and the local unpushed commit {c[:12]} "
                    "The command that produced it (Loom-Command) wasn't recorded, so it can't be replayed on the remote's latest state; stop writing and tell a human")
            plans.append((c, t))
        git("update-ref", self.ref, remote, local, cwd=self.root)
        self._expand(remote)
        renamed: dict[str, str] = {}
        for c, t in plans:
            argv = [self._renamed(x, renamed) for x in json.loads(t["Loom-Command"])]
            name, email, date = git("log", "-1", "--format=%an%x00%ae%x00%ad", "--date=raw", c,
                                    cwd=self.root).stdout.rstrip("\n").split("\0")
            env = {k: v for k, v in os.environ.items()
                   if k not in REPLAY_ENV + ("LOOM_COMMAND", "LOOM_AGENT", "LOOM_GATE_BY", "LOOM_BY_HAND",
                                             "LOOM_SESSION", "LOOM_HARNESS", "LOOM_LEDGER_WRITING")}
            env.update(json.loads(t.get("Loom-Env", "{}")))
            env.update(LOOM_REPLAYING=str(self.common), LOOM_REPLAY_OF=c, LOOM_HARNESS=t.get("Loom-Harness", "unknown"),
                       GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=date)
            for trailer, var in (("Loom-Session", "LOOM_SESSION"), ("Loom-Agent", "LOOM_AGENT")):
                if v := t.get(trailer):
                    env[var] = v
            if by := t.get("Loom-Gate-By"):
                env["LOOM_BY_HAND" if t.get("Loom-Source") == "by-hand" else "LOOM_GATE_BY"] = by
            stdin = json.loads(t["Loom-Input"]) if "Loom-Input" in t else ""
            before = self.head()
            r = subprocess.run([sys.executable, str(LOOM_DIR / "loom.py"), "--root", str(self.root), *argv],
                               cwd=self.root, env=env, input=stdin, capture_output=True, text=True)
            what = f"./loom {' '.join(argv)} ({name}, {date_text(date)})"
            if r.returncode != 0:
                if self.head() != before:
                    git("update-ref", self.ref, before, cwd=self.root)
                self._expand(before)
                reason = (r.stderr or r.stdout).strip().splitlines()
                print(f"this offline write wasn't posted: {what}\n  re-running it on the remote's latest ledger failed: {reason[-1] if reason else '(no output)'}",
                      file=sys.stderr)
                continue
            if t.get("Loom-Event") == "new" and self.head() != before:
                old = t.get("Loom-Id", "")
                new = self._trailers(self.head()).get("Loom-Id", "")
                if old and new and old != new:
                    renamed[old] = new
                    print(f"{old}, created offline, is {new} on the remote ledger (the remote already has {old}): later commands use {new} instead",
                          file=sys.stderr)
            if self._expanded() != self.head():
                self._expand(self.head())

    @staticmethod
    def _renamed(arg: str, renamed: dict[str, str]) -> str:
        for old, new in renamed.items():
            if arg == old or arg.startswith(old + "#"):
                return new + arg[len(old):]
        return arg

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
            if self._has_remote() and self._catch_up():     # nothing local yet, so this only fetches: also when pushing is off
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
        """Record what this write did: the event (an engine word), the deliverable written, the few words in the title, details in trailers (Entry=said → Loom-Entry: said)."""
        self.notes.append({"event": event, "id": id_, "what": what, "rank": rank, "details": details})

    def message(self) -> str:
        notes = self.notes or [{"event": "write", "id": "", "what": "write", "rank": 0, "details": {}}]
        top = max(notes, key=lambda n: n["rank"])                 # at the same rank, take the one recorded first
        ids = list(dict.fromkeys([top["id"]] + [n["id"] for n in notes]))
        ids = [i for i in ids if i]
        by, source = judged_by(), source_of_judgment()
        who = by or actor()
        subject = " ".join(x for x in (top["id"], top["what"] or top["event"]) if x)
        subject = f"{plain(subject)} ({plain(who)}{', ' + source if source else ''})"
        trailers = [f"Loom-Id: {plain(i)}" for i in ids] + [f"Loom-Event: {top['event']}"]
        trailers += [f"Loom-{k}: {plain(v)}" for k, v in top["details"].items() if v not in ("", None)]
        trailers += identity_trailers()
        if self.command:
            trailers.append("Loom-Command: " + json.dumps(self.command["argv"]))
            if self.command.get("stdin") is not None:
                trailers.append("Loom-Input: " + json.dumps(self.command["stdin"]))
            if env := {k: os.environ[k] for k in REPLAY_ENV if os.environ.get(k)}:
                trailers.append("Loom-Env: " + json.dumps(env))
        return subject + "\n\n" + "\n".join(trailers) + "\n"

    def _commit(self, parent: str) -> str:
        """If the private checkout changed, commit it on parent and move the ledger (only while it is still at parent); returns the new commit, empty string if nothing changed."""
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

    def write(self, fn, event: str = "", id_: str = "", what: str = "", **details):
        """Run fn on the ledger's latest state to produce a commit; if the push is rejected, run it again on the new latest state.
        event/id_/what/details: what this command did (see note); statuses and gates touched in fn are recorded separately.
        When fn fails midway (die), the changes it already saved are still posted ("other fields saved"), then it exits with failure."""
        guard = self.before_write or (lambda: None)
        self.notes = []
        if not self.enabled:
            guard()
            return fn()
        self.ensure(quiet=True)
        with self._lock():
            try:
                for _ in range(5):
                    online = self._online() and self._catch_up() is not None   # can't reach the remote: write locally first, push on the next sync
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
                    except SystemExit as x:
                        failed, result = x, None
                    finally:
                        os.environ.pop("LOOM_LEDGER_WRITING", None)
                    new = self._commit(parent)
                    if new and online and not self._push(new):
                        if self._remote_head() is None:     # disconnected while pushing: stays local, pushed on the next sync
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
        """The ledger's latest commit, confirmed fetchable by everyone: when pushing is on, catch up with the remote and push local first; stop if the push fails.
        The pointer on main back to the ledger (Loom-Ledger) may only point to such a commit (design/two-histories.md "When merging into main, the two histories point at each other")."""
        if not self.enabled:
            return ""
        with self._lock():
            if self._online():
                remote = self._catch_up()
                if self.head() and remote != self.head() and (remote is None or not self._push(self.head())):
                    die("the ledger can't be pushed to the remote: pointers on main must point to ledger commits everyone can fetch. Make the ledger pushable first (./loom ledger sync), then merge")
        return self.head()

    def sessions(self, id_: str) -> list[str]:
        """All sessions in the ledger that handled id_, in order: the Loom-Session recorded on the commits that wrote to it (Loom-Id)."""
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
        """Before reading: try to get the remote's latest ledger (silently skipped when offline); if local is ahead, push it; the snapshot follows."""
        if not self.enabled:
            return
        if not self.head() and not (self._has_remote() and self._remote_head()):
            return  # no ledger here or on the remote yet: reads don't create it; the first write does
        if os.environ.get("LOOM_LEDGER_WRITING") == str(self.common):
            return  # inside a write transaction (hooks, module commands): what's read is the copy being written
        with self._lock():
            if self._online():
                remote = self._catch_up()
                if remote is not None and self.head() and remote != self.head():
                    self._push(self.head())
            elif not self.head():
                self._catch_up()                            # pushing is off: the ledger missing here is still fetched
            if self._expanded() != self.head():
                self._expand(self.head())
            self.export()

    # ---------------------------------------------------------------- snapshot
    def export(self):
        """Export the ledger as a read-only snapshot under .ledger/: rewrite only files that differ from the ledger, delete extras, and README says which commit it was exported from."""
        if not self.enabled:
            return
        head = self.head()
        snap = self.snapshot
        want: dict[str, str] = {}
        if head:
            out = git("ls-tree", "-r", "-z", head, cwd=self.root).stdout
            for item in filter(None, out.split("\0")):
                meta, path = item.split("\t", 1)
                if path != SNAPSHOT_README:
                    want[path] = meta.split()[2]
        snap.mkdir(exist_ok=True)
        have = {p.relative_to(snap).as_posix(): p for p in snap.rglob("*") if p.is_file() or p.is_symlink()}
        stale = [path for path, sha in want.items()
                 if path not in have or have[path].is_symlink() or blob_sha(have[path].read_bytes()) != sha]
        if stale:
            data = subprocess.run(["git", "cat-file", "--batch"], cwd=self.root, capture_output=True,
                                  input="".join(want[p] + "\n" for p in stale).encode()).stdout
            pos = 0
            for path in stale:
                header_end = data.index(b"\n", pos)
                size = int(data[pos:header_end].split()[2])
                body = data[header_end + 1:header_end + 1 + size]
                pos = header_end + 1 + size + 1
                self._put(snap / path, body)
        for path, p in have.items():
            if path not in want and path != SNAPSHOT_README:
                p.unlink()
        for d in sorted((d for d in snap.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts)):
            if not any(d.iterdir()):
                d.rmdir()
        when = git("log", "-1", "--format=%ci", head, cwd=self.root).stdout.strip() if head else ""
        readme = (f"# Read-only snapshot of the shared ledger\n\n"
                  f"Exported from commit `{head or '(no commit yet)'}` of ledger `{self.ref}`" + (f" ({when})" if when else "") + ".\n\n"
                  "This is only for humans to browse: `./loom` never reads it, edits here are not posted, and the next run of `./loom` overwrites them."
                  "To change deliverables use `./loom` (set / add / write …); the board is `./loom board`. If deleted, re-export with `./loom ledger snapshot`.\n")
        r = snap / SNAPSHOT_README
        if not r.is_file() or r.read_text(encoding="utf-8") != readme:
            self._put(r, readme.encode())

    @staticmethod
    def _put(p: Path, data: bytes):
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists() or p.is_symlink():
            p.unlink()
        p.write_bytes(data)
        p.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    def drop_snapshot(self):
        if self.enabled and self.snapshot.exists():
            for p in self.snapshot.rglob("*"):
                if p.is_file():
                    p.chmod(stat.S_IRUSR | stat.S_IWUSR)
            shutil.rmtree(self.snapshot)
