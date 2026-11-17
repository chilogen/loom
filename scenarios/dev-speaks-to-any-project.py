# Scenario: the scaffold, AGENTS.md, developer role, entry guide, requirement template and to-dos of a project with nothing but dev mention no Python, scenarios/ or scenarios/run
# Checks: REQ-33 Design 2 "Everything dev says holds for any software project"
from lib import *
import re

plain = Path(str(GAME) + ".dev")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)
loom("new", "requirement", "readable page")

said = re.compile(r"python|scenarios/", re.I)
texts = {}
# The scaffold: what init lays down for people to read. The ./loom launcher and its lock are
# the engine's; dot directories hold generated harness and rule output (role and guide are read below).
for name in git("ls-files", "-co", "--exclude-standard", "-z").split("\0"):
    if name and name not in ("loom", "loom.lock") and not name.startswith("."):
        texts[name] = Path(name).read_text(errors="replace")
assert "AGENTS.md" in texts, sorted(texts)
texts["./loom role developer"] = loom("role", "developer")
texts["./loom guide"] = loom("guide")
texts["requirement overview (./loom show REQ-1)"] = loom("show", "REQ-1")
texts["requirement template (./loom show REQ-1 <every section>)"] = loom(
    "show", "REQ-1", "want", "said", "questions", "design", "scenarios", "thoughts", "changes", "results", "left"
)
texts["to-dos (./loom next)"] = loom("next")
texts["to-dos (./loom next dev)"] = loom("next", "dev")

bad = [
    f"{where}: {line.strip()}"
    for where, text in texts.items()
    for line in text.splitlines()
    if said.search(line)
]
if bad:
    fail("dev speaks of Python or scenarios/:\n" + "\n".join(bad))
