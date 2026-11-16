# Scenario: an order that is refused (already taken, or taken over too soon) changes nothing — the taken requirement's worktree is not brought up to date with a moved main nor prepared again, the main checkout is untouched, and the order stays with the one who holds it
# Checks: REQ-5 Design "order prepares and returns a workspace" — a refused order claims nothing and touches no workspace
# Approved: quantuzo
from lib import *

fw = framework().resolve()

# A project capability prepares every workspace and leaves one line each time it does.
m = Path("project/extensions/prep")
m.mkdir(parents=True)
write(
    m / "module.toml",
    'name = "prep"\nversion = "0.0.1"\nsummary = "prepares a workspace"\n\n[[hooks]]\non = "workspace:ready"\n'
    'run = "echo ready >> .prepared"\ndescription = "assets are in place"\n',
)
loom("sync")
with open(".gitignore", "a") as f:
    f.write(".prepared\n")
git("add", "-A")
git("commit", "-qm", "workspace preparation")
loom("new", "requirement", "readable page")

# Someone takes REQ-1 and commits work on its branch in its worktree.
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
one = Path(order["workspace"])
write(one / "notes.txt", "work in progress\n")
git("add", "notes.txt", cwd=one)
git("commit", "-qm", "work in progress", cwd=one)
head = git("rev-parse", "HEAD", cwd=one)
assert (one / ".prepared").read_text() == "ready\n"

# Main moves on.
write("other.txt", "landed elsewhere\n")
git("add", "other.txt")
git("commit", "-qm", "main moves")
main_head = git("rev-parse", "HEAD")
before = git("status", "--porcelain")

# Another session asks for the same order, and then tries to take it over too soon: both refused.
contains(refused(loom, "order", "REQ-1", "--as", "developer"), "already been taken")
contains(refused(loom, "order", "REQ-1", "--as", "developer", "--takeover"), "can't take over")

# The worktree is as its holder left it: not rebased onto main, not prepared again.
assert git("rev-parse", "HEAD", cwd=one) == head
assert git("branch", "--show-current", cwd=one).strip() == order["branch"]
git("merge-base", "--is-ancestor", "main", "HEAD", cwd=one, expected=1)
assert (one / ".prepared").read_text() == "ready\n"
assert not git("status", "--porcelain", cwd=one).strip()

# The main checkout is untouched, and the order is still the holder's.
assert git("rev-parse", "HEAD") == main_head
assert git("branch", "--show-current").strip() == "main"
assert git("status", "--porcelain") == before
loom("add", "REQ-1", "thought", "text=still mine", env={"LOOM_ORDER": order["token"]}, cwd=one)
