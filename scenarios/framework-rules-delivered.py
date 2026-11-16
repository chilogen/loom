# Scenario: in the framework repository itself, ./loom setup attaches Loom's rules pack to jitr without complaint, and its rules are then delivered: an AI's attempt to create a deliverable by writing a file with a status into the ledger snapshot is blocked by the ledger rule
# Checks: REQ-1 "Design": the framework repository is a Loom project whose rules, moved into the practice's rules/, are delivered by jitr
from lib import *

assert shutil.which("jitr"), "jitr isn't installed"
framework()
absent(loom("setup", combined=True), "pack add failed")
contains(sh("jitr pack list", combined=True), "loom")
body = json.dumps(
    {
        "hook_event_name": "PreToolUse",
        "session_id": "turn-1",
        "cwd": str(Path.cwd()),
        "tool_name": "Write",
        "tool_input": {
            "file_path": str(Path(".ledger/pipeline/defects/FIX-9-by-hand.md").resolve()),
            "content": "---\nid: FIX-9\nstatus: fixed\n---\n",
        },
    }
)
r = subprocess.run(
    ["jitr", "hook", "--harness", "claude-code"],
    input=body,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
)
assert r.returncode == 2, r.stdout + r.stderr
contains(r.stdout + r.stderr, "loom/loom.ledger-cli")
