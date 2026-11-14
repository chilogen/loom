# Scenario: when bringing a requirement's branch up to date conflicts, enter stops, names the conflicted files and says to run it again; the Agent only edits files and runs the same command, and loom carries the rebase through; --abort returns to where it was before entering
# Checks: REQ-27 Design "Entering is a loom command" (loom runs every git step; the Agent only edits files)
# Approved: quantuzo
from lib import *

framework()
write("notes.txt", "base\n")
git("add", "notes.txt")
git("commit", "-qm", "notes")
loom("new", "requirement", "readable page")
loom("enter", "REQ-1")
write("notes.txt", "branch\n")
git("commit", "-qam", "branch side")
git("switch", "-q", "main")
write("notes.txt", "main\n")
git("commit", "-qam", "main side")
out = refused(loom, "enter", "REQ-1")
contains(out, "notes.txt")
contains(out, "loom enter REQ-1")
write("notes.txt", "both\n")
loom("enter", "REQ-1")
assert git("branch", "--show-current").strip() == "REQ-1-readable-page"
assert not Path(git("rev-parse", "--git-path", "rebase-merge").strip()).exists()
git("merge-base", "--is-ancestor", "main", "HEAD")
assert Path("notes.txt").read_text() == "both\n"
contains(git("log", "--format=%s", "main..HEAD"), "branch side")
git("switch", "-q", "main")
write("notes.txt", "main again\n")
git("commit", "-qam", "main again")
before = git("rev-parse", "REQ-1-readable-page")
refused(loom, "enter", "REQ-1")
loom("enter", "REQ-1", "--abort")
assert git("branch", "--show-current").strip() == "main"
assert git("rev-parse", "REQ-1-readable-page") == before
assert not Path(git("rev-parse", "--git-path", "rebase-merge").strip()).exists()
