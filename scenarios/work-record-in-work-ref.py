# Scenario: active work records live under refs/loom/work/<ID> (never in refs/loom/ledger or the code worktree), materialize into records/<ID>.md in the squash commit on main at done, archive to refs/loom/archive/work/<ID> on dropped, and refuse further writes once finished
# Checks: REQ-53 Design 1-4; supersedes REQ-51
from lib import *
import re

fw = framework().resolve()
side = Path(str(fw) + "_worktree")
verify("true")
human = {"LOOM_GATE_BY": "quantuzo"}

loom("new", "requirement", "readable page")
loom("new", "requirement", "dropped idea")
ledger_before = git("rev-parse", "refs/loom/ledger").strip()

# Reading before any work record exists creates neither a worktree nor a work ref.
loom("show", "REQ-1")
loom("export", "REQ-1")
assert not (side / "REQ-1").exists()
refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-1")

# Writing work-record entries from main before order/enter writes to refs/loom/work/REQ-1
# without creating a worktree, switching/dirtying main, claiming, or moving refs/loom/ledger.
loom("add", "REQ-1", "thought", "text=tried a modal first", "by=developer")
loom("add", "REQ-1", "left", "text=add dark mode")
assert not (side / "REQ-1").exists()
assert git("branch", "--show-current").strip() == "main"
assert git("status", "--porcelain") == ""
assert not Path("records/REQ-1.md").exists()
assert git("rev-parse", "refs/loom/ledger").strip() == ledger_before
refused(git, "grep", "-q", "tried a modal first", "refs/loom/ledger")

work_text = git("show", "refs/loom/work/REQ-1:REQ-1.md")
contains(work_text, "tried a modal first")
contains(work_text, "L-1 add dark mode")
assert not re.search(r"^owner: *[^ \n]", loom("show", "REQ-1"), re.M)
contains(loom("show", "REQ-1"), "status: wanted")
contains(loom("show", "REQ-1"), "refs/loom/work/REQ-1")
contains(loom("show", "REQ-1", "thoughts"), "tried a modal first")
contains(loom("export", "REQ-1"), "tried a modal first")

# Take an order; adding and resolving work-record entries inside the worktree keeps it completely clean.
order1 = json.loads(loom("order", "REQ-1", "--as", "developer"))
one = Path(order1["workspace"])
e1 = {"LOOM_ORDER": order1["token"]}
loom("add", "REQ-1", "change", "text=switched to inline cards", env=e1, cwd=one)
loom("resolve", "REQ-1#L-1", "REQ-2", env=e1, cwd=one)
assert git("status", "--porcelain", cwd=one) == ""
assert not (one / "records/REQ-1.md").exists()
work_text = git("show", "refs/loom/work/REQ-1:REQ-1.md")
contains(work_text, "switched to inline cards")
contains(work_text, "[x] L-1 add dark mode → REQ-2")

# Takeover logs into refs/loom/work/REQ-1 (no dirty worktree) and voids the old token even for work-record adds.
again = json.loads(
    loom("order", "REQ-1", "--as", "developer", "--takeover", env={"LOOM_STALE_AFTER_HOURS": "0"})
)
e1_new = {"LOOM_ORDER": again["token"]}
assert git("status", "--porcelain") == ""
assert git("status", "--porcelain", cwd=one) == ""
contains(git("show", "refs/loom/work/REQ-1:REQ-1.md"), "took over from developer")
contains(refused(loom, "add", "REQ-1", "thought", "text=stale token", env=e1, cwd=one), "taken over")

# Land REQ-1: records/REQ-1.md is materialized into the single squash commit on main, and refs/loom/work/REQ-1 is deleted.
loom("write", "REQ-1", "design", input="Inline cards.\n", env=e1_new, cwd=one)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/cards.py\n", env=e1_new, cwd=one)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e1_new, cwd=one)
loom("set", "REQ-1", "traced=yes", env=e1_new, cwd=one)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env=human, cwd=one)
loom("set", "REQ-1", "status=building", env=e1_new, cwd=one)
write(one / "cards.txt", "inline\n")
git("add", "cards.txt", cwd=one)
git("commit", "-qm", "[REQ-1] inline cards", cwd=one)
loom("set", "REQ-1", "status=done", env=e1_new, cwd=one)

assert not one.exists()
assert git("status", "--porcelain") == ""
refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-1")
landed_rec = git("show", "main:records/REQ-1.md")
for text in ("tried a modal first", "switched to inline cards", "[x] L-1 add dark mode → REQ-2", "took over from developer"):
    contains(landed_rec, text)
contains(git("show", "--stat", "main"), "records/REQ-1.md")
contains(loom("show", "REQ-1"), "records/REQ-1.md")
contains(loom("show", "REQ-1", "thoughts", "changes"), "switched to inline cards")

# Drop REQ-2 (even without ever creating a code branch): refs/loom/work/REQ-2 is archived to refs/loom/archive/work/REQ-2.
loom("add", "REQ-2", "thought", "text=reason we considered it", "by=developer")
assert not (side / "REQ-2").exists()
loom("set", "REQ-2", "status=dropped", "decided_by=quantuzo", env=human)
refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-2")
contains(git("show", "refs/loom/archive/work/REQ-2:REQ-2.md"), "reason we considered it")
contains(loom("show", "REQ-2", "thoughts"), "reason we considered it")
assert not Path("records/REQ-2.md").exists()

# Terminal deliverables (done or dropped) refuse further work-record writes without recreating refs or dirtying main.
refused(loom, "add", "REQ-1", "thought", "text=after done", "by=developer")
refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-1")
absent(Path("records/REQ-1.md").read_text(), "after done")

refused(loom, "add", "REQ-2", "thought", "text=after dropped", "by=developer")
refused(git, "rev-parse", "-q", "--verify", "refs/loom/work/REQ-2")
assert git("status", "--porcelain") == ""
