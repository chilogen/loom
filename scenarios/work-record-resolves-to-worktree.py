# Scenario: work-record entries resolve by deliverable ID to the deliverable's own worktree (auto-creating it for an active deliverable without claiming or dirtying main), show/export read it from any checkout, cross-worktree add/resolve/takeover land in the deliverable's worktree rather than the caller's, and terminal deliverables (done/dropped) refuse further work-record writes without recreating a worktree or dirtying main
# Checks: REQ-51 Design 1-4
from lib import *
import re

fw = framework().resolve()
side = Path(str(fw) + "_worktree")
verify("true")
human = {"LOOM_GATE_BY": "quantuzo"}

loom("new", "requirement", "readable page")
loom("new", "requirement", "other work")

# Reading before any worktree exists does not create one.
loom("show", "REQ-1")
loom("export", "REQ-1")
assert not (side / "REQ-1").exists()

# Writing a work-record entry from main before order/enter creates REQ-1's worktree
# without switching main, claiming, or leaving untracked files on main.
added = loom("add", "REQ-1", "thought", "text=tried a modal first", "by=developer")
loom("add", "REQ-1", "left", "text=add dark mode")
one = side / "REQ-1"
assert git("branch", "--show-current").strip() == "main"
assert git("status", "--porcelain") == ""
assert not Path("records/REQ-1.md").exists()
assert (one / "records/REQ-1.md").is_file()
contains(added, str(one / "records/REQ-1.md"))
contains((one / "records/REQ-1.md").read_text(), "tried a modal first")
contains((one / "records/REQ-1.md").read_text(), "L-1 add dark mode")
assert not re.search(r"^owner: *[^ \n]", loom("show", "REQ-1"), re.M)
contains(loom("show", "REQ-1"), "status: wanted")

# Reading from main sees the live work record in REQ-1's worktree.
contains(loom("show", "REQ-1", "thoughts"), "tried a modal first")
contains(loom("export", "REQ-1"), "tried a modal first")

# main moves ahead; taking an order reuses the worktree cleanly with the work record intact.
write("unrelated.txt", "main moved\n")
git("add", "unrelated.txt")
git("commit", "-qm", "unrelated main commit")
order1 = json.loads(loom("order", "REQ-1", "--as", "developer"))
assert Path(order1["workspace"]) == one
e1 = {"LOOM_ORDER": order1["token"]}
contains((one / "records/REQ-1.md").read_text(), "tried a modal first")

# Cross-worktree add and resolve from another requirement's worktree land in REQ-1's worktree.
order2 = json.loads(loom("order", "REQ-2", "--as", "developer"))
two = Path(order2["workspace"])
loom("add", "REQ-1", "change", "text=switched to inline cards", env=e1, cwd=two)
loom("resolve", "REQ-1#L-1", "REQ-2", env=e1, cwd=two)
assert git("status", "--porcelain", cwd=two) == ""
assert not (two / "records/REQ-1.md").exists()
rec1 = (one / "records/REQ-1.md").read_text()
contains(rec1, "switched to inline cards")
contains(rec1, "[x] L-1 add dark mode → REQ-2")

# Takeover from main logs its thought in REQ-1's worktree and leaves main clean.
again = json.loads(
    loom("order", "REQ-1", "--as", "developer", "--takeover", env={"LOOM_STALE_AFTER_HOURS": "0"})
)
e1 = {"LOOM_ORDER": again["token"]}
assert git("status", "--porcelain") == ""
assert not Path("records/REQ-1.md").exists()
contains((one / "records/REQ-1.md").read_text(), "took over from developer")

# Land REQ-1 and drop REQ-2; neither allows further work-record writes.
loom("write", "REQ-1", "design", input="Inline cards.\n", env=e1, cwd=one)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/cards.py\n", env=e1, cwd=one)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e1, cwd=one)
loom("set", "REQ-1", "traced=yes", env=e1, cwd=one)
loom("set", "REQ-1", "design_by=quantuzo", "scenarios_by=quantuzo", env=human, cwd=one)
loom("set", "REQ-1", "status=building", env=e1, cwd=one)
write(one / "cards.txt", "inline\n")
git("add", "cards.txt", cwd=one)
git("commit", "-qm", "[REQ-1] inline cards", cwd=one)
loom("set", "REQ-1", "status=done", env=e1, cwd=one)
loom("set", "REQ-2", "status=dropped", "decided_by=quantuzo", env=human)

assert not one.exists()
assert not two.exists()
assert git("status", "--porcelain") == ""

refused(loom, "add", "REQ-1", "thought", "text=after done", "by=developer")
assert not one.exists()
assert git("status", "--porcelain") == ""
absent(Path("records/REQ-1.md").read_text(), "after done")

refused(loom, "add", "REQ-2", "thought", "text=after dropped", "by=developer")
assert not two.exists()
assert git("status", "--porcelain") == ""
assert not Path("records/REQ-2.md").exists()

# Landed work record remains readable from main.
shown = loom("show", "REQ-1", "thoughts", "changes")
contains(shown, "tried a modal first")
contains(shown, "switched to inline cards")
