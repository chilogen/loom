# Scenario: shell writes to any ledger snapshot directory are blocked and directed through ./loom, while reading the snapshot and editing ordinary project files remain allowed
# Checks: FIX-13; REQ-21 Design (./loom is the only writer; .ledger/ is a read-only snapshot)
# Proposed: awaiting human approval
from lib import *
import shlex

assert shutil.which("jitr"), "jitr isn't installed"
framework()
loom("new", "requirement", "snapshot shell guard")
req = next(Path(".ledger/requirements").glob("*-REQ-1-*.md"))
original = req.read_text()
failures = []
number = 0


def check(cmd, should_block):
    global number
    number += 1
    body = json.dumps({
        "hook_event_name": "PreToolUse",
        "session_id": f"snapshot-shell-{number}",
        "cwd": str(Path.cwd()),
        "tool_name": "Bash",
        "tool_input": {"command": cmd},
    })
    r = subprocess.run(
        ["jitr", "hook", "--harness", "claude-code"], input=body,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    out = r.stdout + r.stderr
    denied = r.returncode == 2 or '"deny"' in out
    if should_block:
        if not denied or "./loom write" not in out:
            failures.append(f"expected block and ./loom write guidance: {cmd}\n{out}")
    elif r.returncode != 0 or denied:
        failures.append(f"expected allowed: {cmd}\n{out}")


# Submit tool events only: the potentially destructive shell commands never execute.
paths = [str(req), str(req.resolve()),
         ".ledger/custom-records/new.md", ".ledger/BOARD.md",
         ".ledger/pipeline/defects/FIX-9-example.md"]
for path in paths:
    q = shlex.quote(path)
    for cmd in (
        f"sed -i 's/a/b/' {q}",
        f"perl -pi -e 's/a/b/' {q}",
        f"echo x > {q}", f"echo x >> {q}", f"echo x | tee {q}",
        f"cp /tmp/draft.md {q}", f"mv /tmp/draft.md {q}",
        f"rm {q}", f"touch {q}", f"truncate -s 0 {q}",
        f"python3 -c \"from pathlib import Path; Path('{path}').write_text('x')\"",
    ):
        check(cmd, True)
for cmd in (
    f"cat {shlex.quote(str(req))}",
    f"cp {shlex.quote(str(req))} /tmp/snapshot-copy.md",
    "./loom write REQ-1 design < /tmp/design.md",
    "sed -i 's/a/b/' README.md",
    "echo x > docs/example.md",
):
    check(cmd, False)
assert req.read_text() == original
assert not failures, "\n\n".join(failures)
