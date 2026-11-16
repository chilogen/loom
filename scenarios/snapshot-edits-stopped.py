# Scenario: with the rules pack attached, an AI's attempt to write or edit any file of the read-only ledger snapshot (.ledger/) with its file tools is stopped before it happens and told to use ./loom write — a deliverable's body as much as a status line, an existing file as much as a new one; editing a file outside the snapshot is not stopped
# Checks: design/two-histories.md "The ledger is nobody's branch, written only by ./loom": ./loom is the only path that writes it; the snapshot is read-only
from lib import *
import re

assert shutil.which("jitr"), "jitr isn't installed"
loom("setup")
contains(loom("new", "thread", "parry"), "THREAD-1")
req = next(Path(".ledger").rglob("*THREAD-1*.md"))
status = re.search(r"^status: (\S+)", req.read_text(), re.M)[1]
n = 0


def stopped(tool, path, **tool_input):
    global n
    n += 1
    body = json.dumps(
        {
            "hook_event_name": "PreToolUse",
            "session_id": f"turn-{n}",
            "cwd": str(Path.cwd()),
            "tool_name": tool,
            "tool_input": dict(tool_input, file_path=str(Path(path).resolve())),
        }
    )
    r = subprocess.run(
        ["jitr", "hook", "--harness", "claude-code"],
        input=body,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    out = r.stdout + r.stderr
    return (r.returncode == 2 or '"deny"' in out) and "./loom write" in out


assert stopped(
    "Edit",
    req,
    old_string="# THREAD-1",
    new_string="# THREAD-1\nThe parry window is 0.2 s.",
)
assert stopped("Edit", req, old_string="status: " + status, new_string="status: done")
assert stopped("Write", req, content=req.read_text() + "\nmore\n")
assert stopped(
    "Write", req.with_name("THREAD-9-by-hand.md"), content="# THREAD-9\n"
)
assert not stopped("Edit", "README.md", old_string="Loom", new_string="Loom!")
