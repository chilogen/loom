# Scenario: ./loom batch validates input and LOOM_ORDER before mutating state, refuses merge/terminal set transitions, and rolls back ledger and worktree records atomically on mid-batch errors
# Checks: REQ-52 Design 1, 4, 5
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
loom("new", "requirement", "rollback target one")
loom("new", "requirement", "rollback target two")

order1 = json.loads(loom("order", "REQ-1", "--as", "developer"))
one = Path(order1["workspace"])
old_token = {"LOOM_ORDER": order1["token"]}

# Seed an existing work record in REQ-1 so rollback restores existing content exactly.
loom("add", "REQ-1", "change", "text=baseline change before batch", env=old_token)
rec1_baseline = git("show", "refs/loom/work/REQ-1:REQ-1.md")

# 1. Malformed, empty, unknown-op, and disallowed merge/terminal set inputs fail before touching ledger or remote.
write(push_log, "")
head_before = git("rev-parse", "refs/loom/ledger").strip()

refused(loom, "batch", input="", env=old_token)
refused(loom, "batch", input="{not json", env=old_token)
refused(loom, "batch", input=json.dumps([{"op": "new", "kind": "requirement", "title": "nope"}]), env=old_token)
refused(loom, "batch", input=json.dumps([{"op": "add", "id": "REQ-1"}]), env=old_token)
err_done = refused(
    loom, "batch",
    input=json.dumps([{"op": "set", "id": "REQ-1", "fields": {"status": "done"}}]),
    env=old_token,
)
contains(err_done, "loom set")
err_drop = refused(
    loom, "batch",
    input=json.dumps([{"op": "set", "id": "REQ-1", "fields": {"status": "dropped"}}]),
    env={"LOOM_ORDER": order1["token"], "LOOM_GATE_BY": "quantuzo"},
)
contains(err_drop, "loom set")

assert git("rev-parse", "refs/loom/ledger").strip() == head_before
assert push_log.read_text() == ""
assert git("show", "refs/loom/work/REQ-1:REQ-1.md") == rec1_baseline

# 2. Taken-over LOOM_ORDER is rejected up front with zero commits, zero pushes, and untouched work ref.
order2 = json.loads(
    loom("order", "REQ-1", "--as", "developer", "--takeover", env={"LOOM_STALE_AFTER_HOURS": "0"})
)
new_token = {"LOOM_ORDER": order2["token"]}
rec1_after_takeover = git("show", "refs/loom/work/REQ-1:REQ-1.md")
write(push_log, "")
head_before = git("rev-parse", "refs/loom/ledger").strip()

stale_err = refused(
    loom, "batch",
    input=json.dumps([
        {"op": "add", "id": "REQ-1", "entry": "said", "fields": {"text": "should not post"}},
        {"op": "add", "id": "REQ-1", "entry": "change", "fields": {"text": "should not touch worktree"}},
    ]),
    env=old_token,
)
contains(stale_err, "taken over")
assert git("rev-parse", "refs/loom/ledger").strip() == head_before
assert push_log.read_text() == ""
assert git("show", "refs/loom/work/REQ-1:REQ-1.md") == rec1_after_takeover
absent(loom("show", "REQ-1", "said"), "should not post")

# 3. Mid-batch failure rolls back ledger edits, existing work ref, and newly created work ref.
write(push_log, "")
head_before = git("rev-parse", "refs/loom/ledger").strip()
failing_ops = [
    {"op": "add", "id": "REQ-1", "entry": "said", "fields": {"text": "rolled back ledger note"}},
    {"op": "add", "id": "REQ-1", "entry": "change", "fields": {"text": "rolled back existing work record"}},
    {"op": "add", "id": "REQ-2", "entry": "thought", "fields": {"text": "rolled back new work record"}},
    {"op": "write", "id": "REQ-1", "section": "no_such_section", "text": "boom\n"},
]
fail_out = refused(loom, "batch", input=json.dumps(failing_ops), env=new_token)
contains(fail_out, "no_such_section")
contains(fail_out, "#4")
absent(fail_out, "rolled back ledger note")
absent(fail_out, "rolled back existing work record")

assert git("rev-parse", "refs/loom/ledger").strip() == head_before
assert push_log.read_text() == ""
assert git("show", "refs/loom/work/REQ-1:REQ-1.md") == rec1_after_takeover
refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-2")
absent(loom("show", "REQ-1", "said"), "rolled back ledger note")
absent(loom("show", "REQ-2", "thoughts"), "rolled back new work record")
