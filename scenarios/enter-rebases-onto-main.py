# Scenario: entering a requirement whose branch exists brings it up to date by rebasing it onto main: main's new work is underneath, the branch's own commits are kept, and the branch stays a straight line; with uncommitted changes it refuses and leaves everything as it was
# Checks: REQ-27 Design "Entering is a loom command" (rebase onto main; needs a clean workspace)
# Approved: quantuzo
from lib import *

framework()
loom("new", "requirement", "readable page")
loom("enter", "REQ-1")
write("card.txt", "card\n")
git("add", "card.txt")
git("commit", "-qm", "card on the branch")
git("switch", "-q", "main")
write("lock.txt", "lock\n")
git("add", "lock.txt")
git("commit", "-qm", "main moved on")
loom("enter", "REQ-1")
assert git("branch", "--show-current").strip() == "REQ-1-readable-page"
git("merge-base", "--is-ancestor", "main", "HEAD")
assert git("log", "--format=%s", "main..HEAD").strip() == "card on the branch"
assert not git("log", "--merges", "--format=%h", "main..HEAD").strip()
git("switch", "-q", "main")
write("lock.txt", "lock 2\n")
git("commit", "-qam", "main again")
with open("lock.txt", "a") as f:
    f.write("half-done\n")
before = git("rev-parse", "REQ-1-readable-page")
refused(loom, "enter", "REQ-1")
assert git("branch", "--show-current").strip() == "main"
assert git("rev-parse", "REQ-1-readable-page") == before
contains(Path("lock.txt").read_text(), "half-done")
