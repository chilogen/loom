# Scenario: entering a requirement that nobody has worked on creates its own branch from main, named from its ID and slug, and switches to it; files written before entering come along; entering neither claims it nor changes its status; taking its order from elsewhere puts the workspace on that branch, nothing for the Agent to do; a requirement checked out in another worktree can't be entered here
# Checks: REQ-27 Design "One requirement, one branch, one workspace"; "Entering is a loom command"
# Approved: quantuzo
from lib import *

framework()
loom("new", "requirement", "readable page")
Path("scenarios/todo").mkdir(parents=True, exist_ok=True)
write("scenarios/todo/card.py", "# Scenario: a card is self-contained\n")
loom("enter", "REQ-1")
assert git("branch", "--show-current").strip() == "REQ-1-readable-page"
assert git("rev-parse", "HEAD") == git("rev-parse", "main")
assert Path("scenarios/todo/card.py").is_file()
out = loom("show", "REQ-1")
contains(out, "status: wanted")
import re

assert not re.search(r"^owner: *[^ \n]", out, re.M)
git("add", "-A")
git("commit", "-qm", "card scenario")
git("switch", "-q", "main")
loom("order", "REQ-1", "--as", "developer")
assert git("branch", "--show-current").strip() == "REQ-1-readable-page"
git("switch", "-q", "main")
git("worktree", "add", "-q", str(GAME) + ".elsewhere", "REQ-1-readable-page")
contains(refused(loom, "enter", "REQ-1"), str(GAME) + ".elsewhere")
assert git("branch", "--show-current").strip() == "main"
