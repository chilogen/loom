"""Offline ledger replay: re-run unpushed local commands on top of the remote's latest ledger state."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

from .base import LOOM_DIR, die, git
from .identity import REPLAY_ENV, date_text


def trailers_of(root, commit: str) -> dict[str, str]:
    msg = git("log", "-1", "--format=%B", commit, cwd=root).stdout
    out: dict[str, str] = {}
    for line in msg.splitlines():
        if m := re.match(r"^(Loom-[A-Za-z-]+): (.*)$", line):
            out.setdefault(m[1], m[2])
    return out


def original_blob(ledger, path: str) -> bytes | None:
    """During replay: the content of path on the ledger in the write being replayed (for example an order's token must match the original). None when not replaying or the file doesn't exist."""
    c = os.environ.get("LOOM_REPLAY_OF", "")
    if not c or not ledger.enabled:
        return None
    r = subprocess.run(["git", "cat-file", "blob", f"{c}:{path}"], cwd=ledger.root, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def renamed_arg(arg: str, renamed: dict[str, str]) -> str:
    for old, new in renamed.items():
        if arg == old or arg.startswith(old + "#"):
            return new + arg[len(old):]
    return arg


def replay_commits(ledger, remote: str, local: str):
    """Local writes not yet pushed (remote..local): re-run each one's recorded command on remote in order, keeping the original author and time.
    Re-runs that fail aren't posted, and the person who made that write is told; deliverables created locally while offline that got a different ID on the remote have later commands follow the new ID."""
    pending = git("rev-list", "--reverse", f"{remote}..{local}", cwd=ledger.root).stdout.split()
    plans = []
    for c in pending:
        t = trailers_of(ledger.root, c)
        if "Loom-Command" not in t:
            die(f"the local ledger ({local[:12]}) and the remote's ({remote[:12]}) have diverged, and the local unpushed commit {c[:12]} "
                "The command that produced it (Loom-Command) wasn't recorded, so it can't be replayed on the remote's latest state; stop writing and tell a human")
        plans.append((c, t))
    git("update-ref", ledger.ref, remote, local, cwd=ledger.root)
    ledger._expand(remote)
    renamed: dict[str, str] = {}
    for c, t in plans:
        argv = [renamed_arg(x, renamed) for x in json.loads(t["Loom-Command"])]
        name, email, date = git("log", "-1", "--format=%an%x00%ae%x00%ad", "--date=raw", c,
                                cwd=ledger.root).stdout.rstrip("\n").split("\0")
        env = {k: v for k, v in os.environ.items()
               if k not in REPLAY_ENV + ("LOOM_COMMAND", "LOOM_AGENT", "LOOM_GATE_BY", "LOOM_BY_HAND",
                                         "LOOM_SESSION", "LOOM_HARNESS", "LOOM_LEDGER_WRITING")}
        env.update(json.loads(t.get("Loom-Env", "{}")))
        env.update(LOOM_REPLAYING=str(ledger.common), LOOM_REPLAY_OF=c, LOOM_HARNESS=t.get("Loom-Harness", "unknown"),
                   GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE=date)
        for trailer, var in (("Loom-Session", "LOOM_SESSION"), ("Loom-Agent", "LOOM_AGENT")):
            if v := t.get(trailer):
                env[var] = v
        if by := t.get("Loom-Gate-By"):
            env["LOOM_BY_HAND" if t.get("Loom-Source") == "by-hand" else "LOOM_GATE_BY"] = by
        stdin = json.loads(t["Loom-Input"]) if "Loom-Input" in t else ""
        before = ledger.head()
        r = subprocess.run([sys.executable, str(LOOM_DIR / "loom.py"), "--root", str(ledger.root), *argv],
                           cwd=ledger.root, env=env, input=stdin, capture_output=True, text=True)
        what = f"./loom {' '.join(argv)} ({name}, {date_text(date)})"
        if r.returncode != 0:
            if ledger.head() != before:
                git("update-ref", ledger.ref, before, cwd=ledger.root)
            ledger._expand(before)
            reason = (r.stderr or r.stdout).strip().splitlines()
            print(f"this offline write wasn't posted: {what}\n  re-running it on the remote's latest ledger failed: {reason[-1] if reason else '(no output)'}",
                  file=sys.stderr)
            continue
        if t.get("Loom-Event") == "new" and ledger.head() != before:
            old = t.get("Loom-Id", "")
            new = trailers_of(ledger.root, ledger.head()).get("Loom-Id", "")
            if old and new and old != new:
                renamed[old] = new
                print(f"{old}, created offline, is {new} on the remote ledger (the remote already has {old}): later commands use {new} instead",
                      file=sys.stderr)
        if ledger._expanded() != ledger.head():
            ledger._expand(ledger.head())
