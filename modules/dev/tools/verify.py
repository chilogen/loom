"""Condition for landing (a requirement entering "done", a defect "fixed"): the project's acceptance command ([module.dev] verify) passes.
Its evidence is produced by a program and recorded in "Results"; with no command set it goes through, and "Results" says no program checked it."""
import json
import os
import subprocess
import sys

import loom


def clean_head(reg, doc_id: str) -> str:
    """Return full HEAD commit SHA only when LOOM_ROOT is a clean git worktree (ignoring only this deliverable's work record)."""
    if not loom.is_git(reg.root):
        return ""
    allowed = f"{reg.setting('work_records')}/{doc_id}.md"
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=reg.root,
        capture_output=True,
        text=True,
    )
    if status.returncode != 0:
        return ""
    for line in status.stdout.splitlines():
        path = line[3:].strip('"')
        if path != allowed:
            return ""
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=reg.root, capture_output=True, text=True)
    return head.stdout.strip() if head.returncode == 0 else ""


def trusted_reuse(reg, doc, cmd: str) -> tuple[str, str] | None:
    """Return (source, commit) when a module offers a valid trusted verification attestation for this exact clean commit and command."""
    head = clean_head(reg, doc.id)
    if not head:
        return None
    env = {"LOOM_VERIFY_CMD": cmd, "LOOM_VERIFY_COMMIT": head}
    for _, answer in reg.ask("dev:verify-reuse", doc, env=env):
        try:
            data = json.loads(answer.strip())
        except (ValueError, TypeError):
            continue
        if not isinstance(data, dict):
            continue
        source = str(data.get("source") or "").strip()
        if (
            source
            and data.get("commit") == head
            and data.get("command") == cmd
            and data.get("clean") is True
            and data.get("exit_code") == 0
        ):
            return source, head
    return None


cmd = os.environ.get("LOOM_CFG_VERIFY", "").strip()
doc_id = os.environ.get("LOOM_ID", "")
reg = loom.project() if doc_id else None
doc = loom.Pipeline(reg).get(doc_id) if reg else None

if cmd:
    reused = trusted_reuse(reg, doc, cmd) if doc else None
    if reused:
        source, head = reused
        text = f"Acceptance passed (`{cmd}`, reused trusted verification from {source} on {head[:12]})"
    else:
        r = subprocess.run(cmd, shell=True, cwd=os.environ["LOOM_ROOT"], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"acceptance didn't pass (`{cmd}`):\n{(r.stdout + r.stderr).strip()}")
        text = f"Acceptance passed (`{cmd}`, run by the program on landing)"
else:
    text = "Landed with no program checking acceptance: loom.toml [module.dev] verify is not set"

if doc:
    loom.record(reg, doc, "result", {"text": text})
