# Scenario: ./loom batch executes add, write, set, and resolve from JSON array or NDJSON stdin across ledger deliverables and worktree records in a single transaction, producing one ledger commit and one remote push (preserving Loom-Id aggregation, gate trailer precedence, and offline replay via Loom-Command/Loom-Input)
# Checks: REQ-52 Design 1-4
from lib import *
import stat

fw = framework().resolve()
side = Path(str(fw) + "_worktree")
p = Path("loom.toml")
write(p, p.read_text().replace("push = false", "push = true"))
git("commit", "-q", "-am", "enable ledger push")

remote = Path(str(GAME) + ".remote.git")
push_log = Path(str(GAME) + ".pushes.log")
git("init", "-q", "--bare", remote)
hook = remote / "hooks" / "pre-receive"
hook.write_text(f"#!/bin/sh\necho push >> {str(push_log)!r}\n")
hook.chmod(hook.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

git("remote", "add", "origin", remote)
git("push", "-q", "origin", "main", "--tags")
loom("new", "requirement", "batch primary target")
loom("new", "requirement", "batch secondary target")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
one = Path(order["workspace"])
env_order = {"LOOM_ORDER": order["token"]}
env_both = {"LOOM_ORDER": order["token"], "LOOM_GATE_BY": "quantuzo"}

# Reset push counter and record ledger head before the JSON-array batch.
write(push_log, "")
head_before = git("rev-parse", "refs/loom/ledger").strip()

# 1. JSON array batch mixing write, set, 10+ ledger adds, worktree adds, and resolve.
ops = [
    {"op": "write", "id": "REQ-1", "section": "trace", "text": "Greenfield trace.\n"},
    {"op": "write", "id": "REQ-1", "section": "design", "text": "Line 1 of design.\n\n- Bullet A\n- Bullet B\n"},
    {"op": "set", "id": "REQ-1", "fields": {"traced": "yes"}},
    {"op": "add", "id": "REQ-1", "entry": "question", "fields": {"text": "Use JSON stdin?"}},
]
for i in range(1, 11):
    target = "REQ-1" if i <= 6 else "REQ-2"
    ops.append({"op": "add", "id": target, "entry": "said", "fields": {"text": f"batch note {i}"}})
ops += [
    {"op": "add", "id": "REQ-1", "entry": "thought", "fields": {"text": "batch work thought"}},
    {"op": "add", "id": "REQ-1", "entry": "change", "fields": {"text": "added batch command"}},
    {"op": "add", "id": "REQ-1", "entry": "result", "fields": {"text": "verified single push"}},
    {"op": "resolve", "ref": "REQ-1#Q-1", "route": "Yes, JSON array and NDJSON"},
]

out = loom("batch", input=json.dumps(ops), env=env_both)
contains(out, "REQ-1")
contains(out, "REQ-2")

head_after = git("rev-parse", "refs/loom/ledger").strip()
remote_head = git("--git-dir=" + str(remote), "rev-parse", "refs/loom/ledger").strip()
assert head_after == remote_head
assert git("rev-list", "--count", f"{head_before}..{head_after}").strip() == "1"
assert len(push_log.read_text().splitlines()) == 1

msg = git("log", "-1", "--format=%B", "refs/loom/ledger")
contains(msg, "Loom-Id: REQ-1")
contains(msg, "Loom-Id: REQ-2")
contains(msg, "Loom-Event: batch")
contains(msg, "Loom-Agent: developer")
contains(msg, 'Loom-Command: ["batch"]')
contains(msg, "Loom-Input: ")

# Ledger contents and worktree records all landed in their proper homes; main stays clean.
shown1 = loom("show", "REQ-1", "trace", "design", "said", "questions", "thoughts", "changes", "results")
contains(shown1, "Greenfield trace.")
contains(shown1, "- Bullet B")
contains(shown1, "batch note 6")
contains(shown1, "Yes, JSON array and NDJSON")
contains(shown1, "developer: batch work thought")
contains(shown1, "added batch command")
contains(shown1, "verified single push")
contains(loom("show", "REQ-1"), "traced: yes")
contains(loom("show", "REQ-2", "said"), "batch note 10")
assert git("status", "--porcelain") == ""
assert not Path("records/REQ-1.md").exists()
assert not (one / "records/REQ-1.md").exists()
assert git("rev-parse", "-q", "--verify", "refs/loom/work/REQ-1").strip()

# 2. NDJSON batch including a human gate: single commit + push, and Loom-Event: gate takes precedence.
write(push_log, "")
head_before = head_after
ndjson = "\n".join([
    json.dumps({"op": "add", "id": "REQ-1", "entry": "said", "fields": {"text": "ndjson entry"}}),
    json.dumps({"op": "set", "id": "REQ-1", "fields": {"design_by": "quantuzo"}}),
]) + "\n"
loom("batch", input=ndjson, env=env_both)
head_after = git("rev-parse", "refs/loom/ledger").strip()
assert git("rev-list", "--count", f"{head_before}..{head_after}").strip() == "1"
assert len(push_log.read_text().splitlines()) == 1
msg_gate = git("log", "-1", "--format=%B", "refs/loom/ledger")
contains(msg_gate, "Loom-Event: gate")
contains(loom("show", "REQ-1"), "design_by: quantuzo")
contains(loom("show", "REQ-1", "said"), "ndjson entry")

# 3. Offline batch replays cleanly onto a diverged remote via loom ledger sync without mutating worktrees.
clone_b = Path(str(GAME) + ".second")
git("clone", "-q", remote, clone_b)


def B(*args, **kw):
    return loom(*args, cwd=clone_b, env={"XDG_CACHE_HOME": str(GAME) + ".machine2"}, **kw)


B("setup")
git("remote", "set-url", "origin", str(GAME) + ".nowhere")
offline_ops = [
    {"op": "add", "id": "REQ-2", "entry": "said", "fields": {"text": "offline batch ledger entry"}},
    {"op": "add", "id": "REQ-2", "entry": "thought", "fields": {"text": "offline work thought", "by": "developer"}},
]
loom("batch", input=json.dumps(offline_ops))
# Meanwhile clone B advances the remote ledger so local must replay.
B("add", "REQ-1", "said", "text=remote concurrent note", "by=quantuzo")
git("remote", "set-url", "origin", remote)
loom("ledger", "sync")
contains(B("show", "REQ-2", "said"), "offline batch ledger entry")
contains(loom("show", "REQ-1", "said"), "remote concurrent note")
assert not (Path(str(clone_b) + "_worktree") / "REQ-2").exists()
