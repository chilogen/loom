# Scenario: the framework repository is itself a Loom project: its lock says "use this repository's latest version"; if the engine in the workspace breaks, ./loom answers as usual; the new one is used only after a new version is cut
# Checks: design/project.md "The engine doesn't live in the project; the project only records which version it uses", design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
from lib import *

framework()


def land(title, change):
    """A requirement from wanted to one commit on main, through its own workspace."""
    id = loom("new", "requirement", title).split()[0]
    wt = Path(json.loads(loom("order", id, "--as", "developer"))["workspace"])
    loom("write", id, "design", input=f"{title}.")
    loom("write", id, "scenarios", input="- scenarios/todo/x.py")
    loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", "status=building",
         env={"LOOM_GATE_BY": "quantuzo"})
    change(wt)
    git("add", "-A", cwd=wt)
    git("commit", "-qm", title, cwd=wt)
    loom("set", id, "status=done", cwd=wt)
    return id


def append(path, text):
    def change(wt):
        p = Path(wt) / path
        p.write_text(p.read_text() + text)
    return change

loom("check")
loom("sync", "--check")
assert not any(
    Path(p).exists() for p in (".loom", "requirements", "sessions", ".jitr/units")
)
refused(loom, "new", "thread", "parry")
contains(loom("new", "requirement", "readable page"), "REQ-1")
with open("loomkit/__init__.py", "a") as f:
    f.write('raise SystemExit("engine broken")\n')
refused(command, [sys.executable, "loom.py", "--root", ".", "next"])
contains(loom("next"), "REQ-1")
loom("add", "REQ-1", "said", "text=it has to be understandable")
git("checkout", "-q", "loomkit/__init__.py")
verify("true")
land("change engine", append("loomkit/__init__.py", "# a new version\n"))
contains(loom("version"), "0.1.0")
loom("upgrade")
contains(loom("version"), "0.1.1")
