# Scenario: the design rule delivered to a framework developer points to the requirement's Design section or design/ and never sends drafts through the retired sessions/ directory
# Checks: FIX-12; REQ-1 Design (sessions/ retired; framework rules delivered by jitr)
# Approved: quantuzo
from lib import *

assert shutil.which("jitr"), "jitr isn't installed"
framework()
body = json.dumps({
    "hook_event_name": "PreToolUse",
    "session_id": "design-location",
    "cwd": str(Path.cwd()),
    "tool_name": "Write",
    "tool_input": {
        "file_path": str(Path("design/new-principle.md").resolve()),
        "content": "# New principle\n\nStatus: draft\n",
    },
})
r = subprocess.run(
    ["jitr", "hook", "--harness", "claude-code"], input=body,
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
out = r.stdout + r.stderr
assert r.returncode == 0, out
contains(out, "loom/loom-dev.design-doc")
absent(out, "sessions/")
contains(out, "design/")
assert "requirement" in out.lower() and "design" in out.lower(), out
