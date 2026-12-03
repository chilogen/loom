# Scenario: when a requirement is done, its branch is squashed into one commit with the ID on main, containing the work record of the time and carrying pointers back to the ledger (the requirement, the ledger commit at that moment, every session that handled it), and the branch is deleted; the ledger records that commit on main; blame from any line of code reaches it in one step
# Checks: design/two-histories.md "When merging into main, the two histories point at each other"
from lib import *

fw = framework().resolve()
verify("true")
loom("new", "requirement", "readable page")
order = json.loads(loom("order", "REQ-1", "--as", "developer", env={"LOOM_SESSION": "s-1"}))
token = order["token"]
os.chdir(order["workspace"])
e = {"LOOM_ORDER": token, "LOOM_SESSION": "s-1"}
loom("write", "REQ-1", "design", input="Every judgment card is self-contained.", env=e)
loom("write", "REQ-1", "scenarios", input="- scenarios/todo/page.py", env=e)
loom("write", "REQ-1", "trace", input="Greenfield: touches no existing files.\n", env=e)
loom("set", "REQ-1", "traced=yes", env=e)
loom(
    "set",
    "REQ-1",
    "design_by=quantuzo",
    "scenarios_by=quantuzo",
    "status=building",
    env=dict(e, LOOM_GATE_BY="quantuzo"),
)
for i in range(1, 4):
    with open("page.txt", "a") as f:
        f.write(f"line {i}\n")
    git("add", "page.txt")
    git("commit", "-q", "-m", f"commit {i} during development")
e = {"LOOM_ORDER": token, "LOOM_SESSION": "s-2"}
loom("add", "REQ-1", "thought", "text=render with marked", env=e)
loom("add", "REQ-1", "change", "text=added three lines to the page", env=e)
git("add", "-A")
git("commit", "-q", "-m", "work record")
base = git("rev-parse", "main").strip()
loom("set", "REQ-1", "status=done", env=e)
os.chdir(fw)
assert git("rev-list", "--count", base + "..main").strip() == "1"
assert git("log", "-1", "--format=%s", "main").startswith("[REQ-1]")


def trailer(key):
    return git(
        "log", "-1", f"--format=%(trailers:key={key},valueonly,separator=%x2c)", "main"
    ).strip()


assert trailer("Loom-Id") == "REQ-1"
led = trailer("Loom-Ledger")
git("merge-base", "--is-ancestor", led, "refs/loom/ledger")
git("grep", "-q", "Every judgment card is self-contained", led)
contains(trailer("Loom-Session"), "s-1")
contains(trailer("Loom-Session"), "s-2")
contains(git("show", "main"), "render with marked")
assert {
    l.split()[0]
    for l in git("blame", "-s", "-l", "main", "--", "page.txt").splitlines()
} == {git("rev-parse", "main").strip()}
assert (
    git("for-each-ref", "--format=%(refname)", "refs/heads").strip()
    == "refs/heads/main"
)
contains(loom("show", "REQ-1"), "status: done")
contains(loom("show", "REQ-1"), git("rev-parse", "--short=7", "main").strip())
loom("check")
write("fake.txt", "x\n")
git("add", "fake.txt")
git(
    "commit",
    "-q",
    "-m",
    "[REQ-1] forged",
    "-m",
    "Loom-Id: REQ-1\nLoom-Ledger: 0123456789abcdef0123456789abcdef01234567",
)
contains(refused(loom, "check"), "0123456789ab")
