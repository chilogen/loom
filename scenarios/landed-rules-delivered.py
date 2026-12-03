# Scenario: after a requirement that changes one of the project's rules lands, the main checkout keeps delivering the rules, now the landed version, with no ./loom setup or jitr command run there after landing: jitr reports the rules pack as in effect, and an AI editing an engine file over the length limit is blocked with the changed rule's new wording
# Checks: FIX-23; REQ-1 "Design": the framework repository is a Loom project whose rules, moved into the practice's rules/, are delivered by jitr
from lib import *

assert shutil.which("jitr"), "jitr isn't installed"
fw = framework().resolve()
verify("true")
loom("new", "requirement", "clearer file-length rule")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
workspace = Path(order["workspace"])
e = {"LOOM_ORDER": order["token"]}
loom("write", "REQ-1", "design", input="The file-length rule says how to split.", env=e, cwd=workspace)
loom("write", "REQ-1", "scenarios", input="- clearer-file-length-rule.py", env=e, cwd=workspace)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e, cwd=workspace)
loom("set", "REQ-1", "traced=yes", env=e, cwd=workspace)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", "status=building",
     env=dict(e, LOOM_GATE_BY="quantuzo"), cwd=workspace)

# The developer changes a rule in the workspace and assembles the rules pack there with ./loom sync.
rule = workspace / "project/extensions/loom-dev/rules/loom-dev.engine-file-length.md"
NEW = "Split by thing, not by size (landed wording)."
write(rule, rule.read_text().rstrip("\n") + " " + NEW + "\n")
loom("sync", cwd=workspace)
git("add", "-A", cwd=workspace)
git("commit", "-qm", "clearer file-length rule", cwd=workspace)
loom("set", "REQ-1", "status=done", env=e, cwd=workspace)
assert NEW in git("show", "main:.jitr/loom/units/loom-dev.engine-file-length.md"), "the changed rule didn't land"

# Back in the main checkout: nothing runs there after landing but jitr's own hook.
packs = sh("jitr pack list", combined=True)
line = next((l for l in packs.splitlines() if l.startswith("loom\t")), "")
assert line.endswith("\tok"), f"the main checkout's rules pack isn't in effect after landing:\n{packs}"
write(fw / "loomkit/too_long.py", "x = 1\n" * 400)
body = json.dumps(
    {
        "hook_event_name": "PreToolUse",
        "session_id": "turn-1",
        "cwd": str(fw),
        "tool_name": "Edit",
        "tool_input": {"file_path": str(fw / "loomkit/too_long.py"), "old_string": "x = 1", "new_string": "x = 2"},
    }
)
r = subprocess.run(["jitr", "hook", "--harness", "claude-code"], input=body,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=fw)
assert r.returncode == 2, f"the file-length rule didn't block in the main checkout after landing:\n{r.stdout}{r.stderr}"
contains(r.stdout + r.stderr, NEW)
