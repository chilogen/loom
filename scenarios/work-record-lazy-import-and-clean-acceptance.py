# Scenario: active deliverables with a legacy records/<ID>.md on their branch lazily import into refs/loom/work/<ID> on write and overwrite cleanly on merge, while playable-acceptance submit stays unblocked by work-record writes and rejects any dirty worktree (including legacy uncommitted records/)
# Checks: REQ-53 Design 2-3; REQ-46 refinement
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
loom("enable", "playable-acceptance")
git("add", "-A")
git("commit", "-q", "-m", "enable playable acceptance")

# 1. Legacy in-flight deliverable with records/<ID>.md committed on its branch (no refs/loom/work/<ID> yet).
legacy = loom("new", "requirement", "legacy branch work record").split()[0]
order = json.loads(loom("order", legacy, "--as", "developer"))
ws = Path(order["workspace"])
de = {"LOOM_ORDER": order["token"]}
os.chdir(ws)
loom("write", legacy, "design", input="Legacy requirement works.\n", env=de)
loom("write", legacy, "scenarios", input="- legacy-ok: legacy feature works cleanly\n", env=de)
loom("write", legacy, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", legacy, "traced=yes", env=de)
loom("set", legacy, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", legacy, "status=building", env=de)

# Simulate a pre-REQ-53 branch that already has records/<ID>.md committed on disk.
Path("records").mkdir(parents=True, exist_ok=True)
write(
    f"records/{legacy}.md",
    f"---\nid: {legacy}\ntitle: legacy branch work record\n---\n\n"
    f"# {legacy} legacy branch work record: work record\n\n"
    "## Thoughts <!-- @thoughts -->\n"
    "- 2026-12-01 (developer) legacy thought before upgrade\n\n"
    "## Changes <!-- @changes -->\n\n"
    "## Results <!-- @results -->\n\n"
    "## Left undone <!-- @left -->\n",
)
write("game/legacy.txt", "legacy candidate\n")
git("add", "-A")
git("commit", "-q", "-m", "legacy candidate with work record")

# Reading is pure read-only: sees the legacy entry without creating refs/loom/work/<ID>.
contains(loom("show", legacy, "thoughts"), "legacy thought before upgrade")
refused(git, "rev-parse", "-q", "--verify", f"refs/loom/work/{legacy}")

# Writing lazily imports the legacy content into refs/loom/work/<ID> without dirtying the worktree.
loom("add", legacy, "change", "text=new change after upgrade", env=de)
assert git("status", "--porcelain") == ""
ref_text = git("show", f"refs/loom/work/{legacy}:{legacy}.md")
contains(ref_text, "legacy thought before upgrade")
contains(ref_text, "new change after upgrade")

# Submitting to playable-acceptance succeeds with the clean worktree and pins HEAD without needing any commit for the work record.
candidate = git("rev-parse", "HEAD").strip()
acc = loom("acceptance", "submit", legacy, env=de).split()[0]
assert acc.startswith("ACCEPT-"), acc
assert git("rev-parse", "HEAD").strip() == candidate

# Complete acceptance and land: main:records/<ID>.md has both the legacy and new entries (overwriting the stale branch copy).
review = json.loads(loom("order", acc, "--as", "play-acceptor"))
ae = {"LOOM_ORDER": review["token"]}
loom("add", acc, "assessment", "scenario=legacy-ok", "outcome=pass", "observation=verified", env=ae)
loom("set", acc, "status=passed", env=ae)
loom("set", legacy, "status=done", env=de)
os.chdir(GAME)
landed = git("show", f"main:records/{legacy}.md")
contains(landed, "legacy thought before upgrade")
contains(landed, "new change after upgrade")

# 2. Dirty worktree check in playable-acceptance submit rejects uncommitted records/<REQ>.md (no exemption) and creates no ACCEPT-.
rid = loom("new", "requirement", "reject dirty records").split()[0]
order2 = json.loads(loom("order", rid, "--as", "developer"))
de2 = {"LOOM_ORDER": order2["token"]}
os.chdir(order2["workspace"])
loom("write", rid, "design", input="Clean candidate only.\n", env=de2)
loom("write", rid, "scenarios", input="- clean-only: candidate is clean\n", env=de2)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de2)
loom("set", rid, "traced=yes", env=de2)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de2)
write("game/clean.txt", "candidate\n")
git("add", "-A")
git("commit", "-q", "-m", "clean candidate")

# Adding a work record via loom keeps the worktree clean, while a stray uncommitted records/<REQ>.md on disk is rejected.
loom("add", rid, "result", "text=smoke test passed", env=de2)
assert git("status", "--porcelain") == ""

Path("records").mkdir(parents=True, exist_ok=True)
write(f"records/{rid}.md", "stray legacy uncommitted record\n")
err = refused(loom, "acceptance", "submit", rid, env=de2)
contains(err, f"records/{rid}.md")
absent(loom("board"), f"play {rid}")

# Removing the stray file restores a clean worktree and allows submit to succeed.
Path(f"records/{rid}.md").unlink()
acc2 = loom("acceptance", "submit", rid, env=de2).split()[0]
assert acc2.startswith("ACCEPT-"), acc2
