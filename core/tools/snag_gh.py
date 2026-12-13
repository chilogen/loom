"""Shared GitHub CLI, marker, and ledger helpers for framework snag sync."""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import subprocess
import uuid
from pathlib import Path

import loom

GITHUB_RE = re.compile(r"^(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?$")
ISSUE_RE = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)(?:#.*)?$")
MARKER_RE = re.compile(r"<!--\s*loom-snag:v1\s*\n(\{.*?\})\s*\n-->", re.S)
OUTCOME_RE = re.compile(r"<!--\s*loom-snag-outcome:v1\s*\n(\{.*?\})\s*\n-->", re.S)
TITLE_PREFIX_RE = re.compile(r"^\s*\[?SNAG-[^\s\]]+\]?\s*[:\-]?\s*", re.I)
LABEL = "loom:snag"
OVERLAP = dt.timedelta(minutes=10)


def is_uuid4(value: str) -> bool:
    try:
        parsed_u = uuid.UUID(value)
        return parsed_u.version == 4 and value == str(parsed_u)
    except (ValueError, AttributeError, TypeError):
        return False


def snag_uuid(d) -> str:
    raw = str(d.id).removeprefix("SNAG-")
    if is_uuid4(raw):
        return raw
    existing = str(d.meta.get("source_key") or "")
    if is_uuid4(existing):
        return existing
    loom.die(f"{d.id} does not have a valid UUIDv4 snag ID (expected SNAG-<uuid4>)")


def clean_title(title: str) -> str:
    cleaned = TITLE_PREFIX_RE.sub("", title or "").strip()
    return cleaned or (title or "").strip()


def die_gh(step: str, err: Exception, snag_id: str = "", status: str = "", phase: str = ""):
    detail = str(err).strip() or "GitHub CLI request failed"
    low = detail.lower()
    lines = [f"snag {step} failed: {detail}"]
    if snag_id:
        state = f"{status}/{phase}" if phase else status
        if state:
            lines.append(f"  local state: {snag_id} is {state}")
    if "gh auth login" in low or "authentication" in low or "http 401" in low or "not logged" in low:
        lines.append("  recovery: authenticate with `gh auth login`, then retry"
                     + (f" `./loom snag send {snag_id}`" if snag_id else ""))
    elif phase == "dispatched" and snag_id:
        lines.append(f"  recovery: create result is uncertain; outbox remains dispatched — retry `./loom snag send {snag_id}` "
                     f"to recover by UUID, or link an existing issue with `./loom snag send {snag_id} --link <issue-url>`")
    elif snag_id:
        lines.append(f"  recovery: check network/repository access and retry `./loom snag send {snag_id}`")
    loom.die("\n".join(lines))


def gh(*args, input_text=None):
    if not shutil.which("gh"):
        loom.die("needs the GitHub CLI (gh), logged in with `gh auth login`")
    if input_text is None:
        r = subprocess.run(["gh", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    else:
        r = subprocess.run(["gh", *args], input=input_text, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip() or "GitHub request failed")
    text = r.stdout.strip()
    return json.loads(text) if text.startswith(("{", "[")) else text


def issue_location(url):
    m = ISSUE_RE.match(url)
    if not m:
        loom.die(f"not a GitHub issue URL: {url}")
    return m.group(1), int(m.group(2))


def parsed(regex, body):
    m = regex.search(body or "")
    try:
        return json.loads(m.group(1)) if m else {}
    except json.JSONDecodeError:
        return {}


def marker(body):
    return parsed(MARKER_RE, body)


def outcome(body):
    return parsed(OUTCOME_RE, body)


def upstream_github(reg):
    src = loom.read_lock(reg.root)[0]
    local = reg.root / Path(src).expanduser() if src else None
    if local and not GITHUB_RE.match(src) and local.is_dir():
        src = loom.git("remote", "get-url", "origin", cwd=local, check=False).stdout.strip()
    m = GITHUB_RE.match(src)
    return m.group(1) if m else ""


def source_repo_name(reg) -> str:
    origin = loom.git("remote", "get-url", "origin", cwd=reg.root, check=False).stdout.strip()
    m = GITHUB_RE.match(origin)
    return m.group(1) if m else reg.root.name


def source_marker(reg, d):
    data = {"source_repo": source_repo_name(reg), "source_key": d.meta["source_key"]}
    return "<!-- loom-snag:v1\n" + json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n-->"


def handoff(reg, d):
    body = re.sub(r"^# .*\n", "", loom.strip_comments(d.body), count=1).strip()
    return (source_marker(reg, d) + f"\nLoom source: loomsource_{d.meta['source_key']}\n\n"
            f"> Loom snag from `{source_repo_name(reg)}`. Version {d.meta.get('loom_version') or '?'}.\n\n{body}\n")


def comments(repo, n):
    return list(gh("api", "--paginate", f"repos/{repo}/issues/{n}/comments"))


def mark(reg, id_, updates):
    def write():
        pl = loom.Pipeline(reg)
        pl.transition(pl.get(id_), updates)
    reg.ledger.write(write)
