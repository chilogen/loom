# Scenario: a task may be committed any number of times during development; once merged into main only one commit with the task ID remains, carrying pointers back to the ledger, and every line it changed traces back to that commit
# Checks: one piece of work has only one commit when merged (decided by the human in conversation on 2026-11-11), design/two-histories.md "When merging into main, the two histories point at each other"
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

loom("start", "TASK-1", "--as", "dev", "--worktree")
original = Path.cwd()
os.chdir(".worktrees/TASK-1")
Path("game").mkdir(exist_ok=True)
for i in range(1, 4):
    with open("game/dash.txt", "a") as f:
        f.write(f"line {i}\n")
    git("add", "game")
    git("commit", "-q", "-m", f"[TASK-1] commit {i} during development")
loom("add", "TASK-1", "approach", "text=Move the position directly, no physics.")
loom("add", "TASK-1", "evidence", "text=dash_test → 3 passed")
git("add", "-A")
if git("diff", "--cached", "--name-only").strip():
    git("commit", "-q", "-m", "[TASK-1] work record")
os.chdir(original)
loom("set", "TASK-1", "status=review")
loom("add", "TASK-1", "review", "by=rev", "verdict=pass")
loom("set", "TASK-1", "status=done")
loom("finish", "TASK-1")
loom("finish", "THREAD-1")
subjects = git(
    "log", "main", "--no-merges", "--format=%s", "--", "game/dash.txt"
).splitlines()
assert len(subjects) == 1 and subjects[0].startswith("[TASK-1]")
c = git("log", "main", "--no-merges", "--format=%H", "--", "game/dash.txt").strip()
assert (
    git("log", "-1", "--format=%(trailers:key=Loom-Id,valueonly)", c).strip()
    == "TASK-1"
)
led = git("log", "-1", "--format=%(trailers:key=Loom-Ledger,valueonly)", c).strip()
git("merge-base", "--is-ancestor", led, "refs/loom/ledger")
assert (
    len(
        {
            line.split()[0]
            for line in git("blame", "-s", "main", "--", "game/dash.txt").splitlines()
        }
    )
    == 1
)
assert len(Path("game/dash.txt").read_text().splitlines()) == 3
