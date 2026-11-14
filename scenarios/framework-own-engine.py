# Scenario: the framework repository is itself a Loom project: its lock says "use this repository's latest version"; if the engine in the workspace breaks, ./loom answers as usual; the new one is used only after a new version is cut
# Checks: design/project.md "The engine doesn't live in the project; the project only records which version it uses", design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
from lib import *

framework()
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
with open("loomkit/__init__.py", "a") as f:
    f.write("# a new version\n")
git("commit", "-q", "-am", "change engine")
contains(loom("version"), "0.1.0")
verify("true")
loom("upgrade")
contains(loom("version"), "0.1.1")
