"""Ledger commit identity, posting source, trailers, and formatting helpers."""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import subprocess

from .base import LOOM_DIR
from .harness import adapter_files, load_adapter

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
    if src := source_of_judgment():
        out.append(f"Loom-Source: {src}")
    return out


def date_text(raw: str) -> str:
    """git raw date ("1700000000 +0800") → human-readable time."""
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


def commit_message(notes: list[dict], command: dict | None) -> str:
    items = notes or [{"event": "write", "id": "", "what": "write", "rank": 0, "details": {}}]
    top = max(items, key=lambda n: n["rank"])                 # at the same rank, take the one recorded first
    ids = [i for i in dict.fromkeys([top["id"]] + [n["id"] for n in items]) if i]
    by, source = judged_by(), source_of_judgment()
    who = by or actor()
    subject = " ".join(x for x in (top["id"], top["what"] or top["event"]) if x)
    subject = f"{plain(subject)} ({plain(who)}{', ' + source if source else ''})"
    trailers = [f"Loom-Id: {plain(i)}" for i in ids] + [f"Loom-Event: {top['event']}"]
    trailers += [f"Loom-{k}: {plain(v)}" for k, v in top["details"].items() if v not in ("", None)]
    trailers += identity_trailers()
    if command:
        trailers.append("Loom-Command: " + json.dumps(command["argv"]))
        if command.get("stdin") is not None:
            trailers.append("Loom-Input: " + json.dumps(command["stdin"]))
        if env := {k: os.environ[k] for k in REPLAY_ENV if os.environ.get(k)}:
            trailers.append("Loom-Env: " + json.dumps(env))
    return subject + "\n\n" + "\n".join(trailers) + "\n"
