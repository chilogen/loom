# Scenario: in a dev-only project, jitr delivers loom/dev.trace-breaking-scan as a non-blocking inject reminder when running ./loom write <ID> trace or ./loom set <ID> traced=yes (including with env/cd prefixes), reminding the developer to scan production code, tests, and config/script/asset files for breaking-change references rather than relying only on files named in Design; unrelated loom commands and heredoc mentions do not trigger it
# Checks: REQ-56 Design 4 "Trace breaking-change scan rule", 5 "Neutrality and compatibility"
from lib import *
import re

assert shutil.which("jitr"), "jitr isn't installed"

plain = Path(str(GAME) + ".dev-trace-rule")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)
loom("setup")
loom("new", "requirement", "rename shared port")

n = 0


def hook(cmd):
    global n
    n += 1
    body = json.dumps(
        {
            "hook_event_name": "PreToolUse",
            "session_id": f"trace-scan-{n}",
            "cwd": str(plain),
            "tool_name": "Bash",
            "tool_input": {"command": cmd},
        }
    )
    r = subprocess.run(
        ["jitr", "hook", "--harness", "claude-code"],
        input=body,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=plain,
    )
    out = r.stdout + r.stderr
    assert r.returncode == 0, f"expected non-blocking inject (exit 0) for {cmd!r}, got {r.returncode}:\n{out}"
    return out


# Positive hits: writing Trace or setting traced=yes triggers the non-blocking inject reminder
for cmd in (
    "./loom write REQ-1 trace",
    "LOOM_ORDER=abc123 ./loom write REQ-1 trace",
    "./loom set REQ-1 traced=yes",
    "cd ws && LOOM_ORDER=abc123 ./loom set REQ-1 traced=yes",
):
    out = hook(cmd)
    contains(out, "loom/dev.trace-breaking-scan")
    low = out.lower()
    for word in ("test", "config", "asset", "design"):
        assert word in low, f"expected {word!r} in injected reminder for {cmd!r}:\n{out}"
    m = re.search(r"python|scenarios/|\bplayer\b", out, re.I)
    if m:
        fail(f"non-neutral term {m.group(0)!r} in injected reminder:\n{out}")

# Negative misses: unrelated loom commands or heredoc mentions do not trigger the rule
for cmd in (
    "./loom write REQ-1 design",
    "./loom set REQ-1 status=building",
    "cat > notes.md <<'EOF'\nRun ./loom write REQ-1 trace and ./loom set REQ-1 traced=yes\nEOF",
):
    out = hook(cmd)
    absent(out, "loom/dev.trace-breaking-scan")
