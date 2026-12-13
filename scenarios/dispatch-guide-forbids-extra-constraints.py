# Scenario: the dispatch guide forbids orchestrators from attaching or restating extra coding constraints when handing work to a role (pass only Role + ID), and the extension authoring guide documents agents_md and warns against putting rule-local numeric thresholds in module.toml summary or AGENTS.snippet.md
# Checks: REQ-55 Design 2 "Authoring guidance" & Design 3 "Dispatch boundary"
from lib import *
import re

proj = Path(str(GAME) + ".dispatch-guide")
command([sys.executable, LOOM / "loom.py", "init", proj, "--practice", "dev"])
os.chdir(proj)

guide = loom("guide")
# Dispatch boundary: Hand to loom-<role> passes only role and ID and explicitly forbids extra coding constraints/thresholds.
assert re.search(r"Hand to `loom-<role>`", guide), guide
assert re.search(r"only the role and ID", guide, re.I), guide
assert re.search(r"(do not|don't|never|without)\b.{0,80}(constraint|threshold|coding|rule)", guide, re.I | re.S), (
    "dispatch guide should explicitly forbid orchestrators from adding/restating extra coding constraints or thresholds:\n" + guide
)

extend = loom("guide", "extend")
contains(extend, "agents_md")
assert re.search(r"threshold", extend, re.I), (
    "extend guide should warn against putting rule-local numeric thresholds in summary or AGENTS.snippet.md:\n" + extend
)
assert re.search(r"summary|AGENTS\.snippet\.md", extend), extend

# Core-only AGENTS.md (from core/AGENTS.base.md) also reflects the Role + ID boundary without extra coding constraints.
cfg = Path("loom.toml")
cfg.write_text(re.sub(r"^modules\s*=.*$", "modules = []", cfg.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
loom("sync")
core_agents = Path("AGENTS.md").read_text(encoding="utf-8")
assert re.search(r"Handing to a role", core_agents), core_agents
assert re.search(r"(do not|don't|never|without|no extra)\b.{0,80}(constraint|threshold|coding|rule)", core_agents, re.I | re.S), (
    "core AGENTS.base.md should reflect the no-extra-constraints dispatch boundary:\n" + core_agents
)
