# Scenario: ./loom trace lists the deliverables that landed changes in the given paths on main, oldest first, each with its status and what superseded it; a commit without a pointer is listed, not hidden; a line range answers with everything that shaped those lines and leaves out what only touched the file elsewhere; work not yet on main isn't listed, and nothing is written
# Checks: REQ-32 Design "Finding what landed in a path is a loom command: `./loom trace <path>…`"
from lib import *
import re

fw = framework().resolve()
verify("true")


def land(title, change, supersedes=None, source=None, before_done=None):
    """One requirement from wanted to one commit on main; returns its ID."""
    id = loom("new", "requirement", title, *(["--from", source] if source else [])).split()[0]
    if supersedes:
        loom("set", id, f"supersedes={supersedes}", env={"LOOM_GATE_BY": "quantuzo"})
    order = json.loads(loom("order", id, "--as", "developer"))
    e = {"LOOM_ORDER": order["token"]}
    loom("write", id, "design", input=f"{title}.", env=e)
    loom("write", id, "scenarios", input="- scenarios/todo/x.py", env=e)
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n", env=e)
    loom("set", id, "traced=yes", env=e)
    loom(
        "set",
        id,
        "design_by=quantuzo",
        "scenarios_by=quantuzo",
        "status=building",
        env=dict(e, LOOM_GATE_BY="quantuzo"),
    )
    os.chdir(order["workspace"])
    Path("docs").mkdir(exist_ok=True)
    change()
    git("add", "-A")
    git("commit", "-q", "-m", title)
    if before_done:
        before_done()
    loom("set", id, "status=done", env=e)
    os.chdir(fw)
    return id


def traced(*paths):
    """The deliverable each listed line starts from, in order."""
    out = loom("trace", *paths)
    return [m.group(0) for l in out.splitlines() if (m := re.search(r"[A-Z]+-[0-9]+", l))]


def line_of(out, id):
    return next(l for l in out.splitlines() if re.search(r"[A-Z]+-[0-9]+", l).group(0) == id)


Path("docs").mkdir()
land("notes have three lines", lambda: write("docs/notes.txt", "one\ntwo\nthree\n"))
land("the second line is louder", lambda: write("docs/notes.txt", "one\nTWO\nthree\n"))
land(
    "notes end with a fourth line",
    lambda: (write("docs/notes.txt", "one\nTWO\nthree\nfour\n"), write("docs/other.txt", "other\n")),
)
land("elsewhere", lambda: write("elsewhere.txt", "x\n"), supersedes="REQ-1")
write("docs/notes.txt", "one\nTWO\nthree\nfour\nfive\n")
git("add", "-A")
git("commit", "-q", "-m", "by hand, no deliverable")
unpointed = git("rev-parse", "--short=7", "main").strip()
ledger = git("rev-parse", "refs/loom/ledger")

assert traced("docs/notes.txt") == ["REQ-1", "REQ-2", "REQ-3"]
assert traced("docs") == ["REQ-1", "REQ-2", "REQ-3"]
assert traced("docs/other.txt") == ["REQ-3"]
assert traced("docs/other.txt", "elsewhere.txt") == ["REQ-3", "REQ-4"]
assert traced("docs/notes.txt:2-2") == ["REQ-1", "REQ-2"]
assert traced("docs/notes.txt:4-4") == ["REQ-3"]
out = loom("trace", "docs/notes.txt")
contains(out, unpointed)
contains(line_of(out, "REQ-1"), "done")
contains(line_of(out, "REQ-1"), "REQ-4")
contains(line_of(out, "REQ-1"), "notes have three lines")
absent(line_of(out, "REQ-2"), "REQ-4")
assert git("rev-parse", "refs/loom/ledger") == ledger

loom("new", "requirement", "not landed yet")
loom("enter", "REQ-5")
os.chdir(Path(str(fw) + "_worktree") / "REQ-5")
write("docs/notes.txt", "rewritten\n")
git("add", "-A")
git("commit", "-q", "-m", "still on its branch")
os.chdir(fw)
assert traced("docs/notes.txt") == ["REQ-1", "REQ-2", "REQ-3"]
refused(loom, "trace", "docs/missing.txt")
