# Scenario: an implementer who took an order can start right away: creating the branch and worktree isn't refused because "the task is already claimed"
# Checks: design/posting.md "Order: one role, one ID, one claim" — taking an order is claiming
# Approved: quantuzo
from lib import *

loom("new", "thread", "dash")
loom("add", "THREAD-1", "fr", "text=pressing the dash key moves forward")
loom(
    "add",
    "THREAD-1",
    "ac",
    "text=displacement equals the spec default (automated test)",
)
loom("set", "THREAD-1", "status=review")
loom(
    "set",
    "THREAD-1",
    "status=production",
    "approved_by=tester",
    env={"LOOM_GATE_BY": "tester"},
)
loom("new", "task", "dash displacement", "--from", "THREAD-1")

token = jget(loom("order", "TASK-1", "--as", "implementer"), "token")
e = {"LOOM_ORDER": token}
loom("start", "TASK-1", "--worktree", env=e)
assert Path(".worktrees/TASK-1").is_dir()
loom("start", "TASK-1", "--as", "xiaoming", "--worktree", env=e)
contains(loom("show", "TASK-1"), "owner: implementer")
refused(loom, "start", "TASK-1", "--as", "xiaohong", "--worktree")
refused(loom, "start", "TASK-1", "--as", "implementer", "--worktree")
