# Scenario: entering a requirement creates its worktree beside the main checkout on its own branch, or reuses it, without claiming it or switching the caller; when main moves, entering again rebases the branch there, keeping its own commits in a straight line; unfinished work stays when nothing needs rebasing and stops a rebase that would touch it; on a conflict it names the workspace and the files, the Agent only edits them and runs the same command, and --abort restores the branch
# Checks: REQ-5 Design "enter updates the same workspace"; REQ-27 Design "Entering is a loom command"
# Approved: quantuzo
from lib import *
import re

fw = framework().resolve()
write("notes.txt", "base\n")
git("add", "notes.txt")
git("commit", "-qm", "notes")
loom("new", "requirement", "readable page")
write("draft.txt", "the caller's half-done idea\n")
wt = Path(str(fw) + "_worktree") / "REQ-1"
branch = "REQ-1-readable-page"


def at(*args):
    return git(*args, cwd=wt)


def caller_untouched():
    assert git("branch", "--show-current").strip() == "main"
    assert Path("draft.txt").read_text() == "the caller's half-done idea\n"
    assert not (wt / "draft.txt").exists()


def rebasing():
    return any(Path(at("rev-parse", "--path-format=absolute", "--git-path", d).strip()).exists()
               for d in ("rebase-merge", "rebase-apply"))


# New: its own worktree and branch, from main; neither claimed nor moved on.
contains(loom("enter", "REQ-1"), str(wt))
assert at("branch", "--show-current").strip() == branch
assert at("rev-parse", "HEAD") == git("rev-parse", "main")
out = loom("show", "REQ-1")
contains(out, "status: wanted")
assert not re.search(r"^owner: *[^ \n]", out, re.M)
caller_untouched()

# Main moves: entering again rebases the branch in the same workspace.
write(wt / "card.txt", "card\n")
at("add", "card.txt")
at("commit", "-qm", "card on the branch")
write("lock.txt", "lock\n")
git("add", "lock.txt")
git("commit", "-qm", "main moved on")
contains(loom("enter", "REQ-1"), str(wt))
assert at("branch", "--show-current").strip() == branch
at("merge-base", "--is-ancestor", "main", "HEAD")
assert at("log", "--format=%s", "main..HEAD").strip() == "card on the branch"
assert not at("log", "--merges", "--format=%h", "main..HEAD").strip()
assert len(git("worktree", "list").splitlines()) == 2
caller_untouched()

# Unfinished work there: kept when nothing needs rebasing, and it stops a rebase.
with open(wt / "card.txt", "a") as f:
    f.write("half-done\n")
loom("enter", "REQ-1")
contains((wt / "card.txt").read_text(), "half-done")
write("lock.txt", "lock 2\n")
git("commit", "-qm", "main again", "--", "lock.txt")
before = git("rev-parse", branch)
contains(refused(loom, "enter", "REQ-1"), str(wt))
assert git("rev-parse", branch) == before
contains((wt / "card.txt").read_text(), "half-done")
assert not rebasing()
at("commit", "-qam", "card finished")
loom("enter", "REQ-1")
at("merge-base", "--is-ancestor", "main", "HEAD")

# A conflict: named with its workspace; edit the files, run the same command.
write(wt / "notes.txt", "branch\n")
at("commit", "-qam", "branch side")
write("notes.txt", "main\n")
git("commit", "-qm", "main side", "--", "notes.txt")
out = refused(loom, "enter", "REQ-1")
contains(out, "notes.txt")
contains(out, str(wt))
contains(out, "loom enter REQ-1")
write(wt / "notes.txt", "both\n")
loom("enter", "REQ-1")
assert at("branch", "--show-current").strip() == branch
assert not rebasing()
at("merge-base", "--is-ancestor", "main", "HEAD")
assert (wt / "notes.txt").read_text() == "both\n"
contains(at("log", "--format=%s", "main..HEAD"), "branch side")
contains(at("log", "--format=%s", "main..HEAD"), "card on the branch")
caller_untouched()

# Giving up a conflicted rebase restores the branch.
write("notes.txt", "main again\n")
git("commit", "-qm", "main again", "--", "notes.txt")
before = git("rev-parse", branch)
refused(loom, "enter", "REQ-1")
assert rebasing()
loom("enter", "REQ-1", "--abort")
assert not rebasing()
assert git("rev-parse", branch) == before
assert at("branch", "--show-current").strip() == branch
assert (wt / "notes.txt").read_text() == "both\n"
refused(loom, "enter", "REQ-1", "--abort")
caller_untouched()
out = loom("show", "REQ-1")
contains(out, "status: wanted")
assert not re.search(r"^owner: *[^ \n]", out, re.M)
