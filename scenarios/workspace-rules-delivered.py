# Scenario: the workspace that taking an order or entering prepares carries the project's rules: in it, as in the main checkout, an Agent filling a gate field without a human's go-ahead is stopped by jitr before it happens, and asking for the same workspace again doesn't register it twice
# Checks: REQ-1 "Design": the framework repository is a Loom project whose rules are delivered by jitr; REQ-5 Design "order prepares and returns a workspace"
# Approved:
from lib import *

assert shutil.which("jitr"), "jitr isn't installed"
fw = framework().resolve()


def stopped(where, n):
    body = json.dumps(
        {
            "hook_event_name": "PreToolUse",
            "session_id": f"turn-{n}",
            "cwd": str(where),
            "tool_name": "Bash",
            "tool_input": {"command": "./loom set REQ-1 design_by=quantuzo"},
        }
    )
    r = subprocess.run(["jitr", "hook", "--harness", "claude-code"], input=body,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=where)
    return r.returncode == 2 and "loom/loom.gate-human" in r.stdout + r.stderr


def registered(where):
    out = json.loads(sh("jitr profile list --json"))["data"]
    return [p for p in out if Path(p["path"]).resolve() == (Path(where) / ".jitr").resolve()]


loom("new", "requirement", "readable page")
loom("new", "requirement", "lock by tag")
assert stopped(fw, 1), "the main checkout should stop it"

ordered = Path(json.loads(loom("order", "REQ-1", "--as", "developer"))["workspace"])
assert ordered != fw
assert stopped(ordered, 2), "the workspace an order prepares carries no rules"
assert len(registered(ordered)) == 1
loom("enter", "REQ-1")
json.loads(loom("order", "REQ-1", "--as", "developer", "--takeover", env={"LOOM_STALE_AFTER_HOURS": "0"}))
assert len(registered(ordered)) == 1, "the same workspace was registered twice"

entered = Path(str(fw) + "_worktree") / "REQ-2"
loom("enter", "REQ-2")
assert stopped(entered, 3), "the workspace enter prepares carries no rules"
json.loads(sh("jitr profile list --json"))
