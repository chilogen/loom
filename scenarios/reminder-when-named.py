# Scenario: the wrap-up reminder at the end of a turn appears only when the AI's last reply names a deliverable that exists in this project's ledger; chat, ID-shaped words that aren't deliverables here, and deliverables that don't exist get no reminder
# Checks: REQ-17 "Design": the wrap-up reminder appears only when the turn is about a deliverable
# Approved: quantuzo
from lib import *

assert shutil.which("jitr"), "jitr isn't installed"
loom("setup")
contains(loom("new", "thread", "parry"), "THREAD-1")
n = 0


def reminded(text):
    global n
    n += 1
    body = json.dumps(
        {
            "hook_event_name": "Stop",
            "session_id": f"turn-{n}",
            "cwd": str(Path.cwd()),
            "last_assistant_message": text,
            "stop_hook_active": False,
        }
    )
    return "loom.checkpoint" in command(
        ["jitr", "hook", "--harness", "claude-code"], input=body
    )


assert reminded("Done: THREAD-1's parry window is now 0.2 s, as you said.")
assert not reminded("OK, the dash distance is now 4 tiles.")
assert not reminded("Python follows PEP-8; status codes are in RFC-9110.")
assert not reminded("THREAD-9 would be the next one, if you want it.")
