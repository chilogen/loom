# Scenario: in a dev-only project, the developer role, requirement template (Trace and Design), and entry guide explicitly separate Design (architecture, contracts, and user-facing/system entrypoints — not an exhaustive file list) from Trace (./loom trace history lookup plus repo-wide reference scanning across production code, tests, and config/script/asset files for breaking changes), while staying project-neutral
# Checks: REQ-56 Design 1 "Developer role", 2 "Requirement template", 3 "Entry guide", 5 "Neutrality and compatibility"
from lib import *
import re

plain = Path(str(GAME) + ".dev-design-vs-trace")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)

loom("new", "requirement", "refactor storage contract")

role = loom("role", "loom-developer")
trace_tpl = loom("show", "REQ-1", "trace")
design_tpl = loom("show", "REQ-1", "design")
guide = loom("guide")

# Role: Trace covers ./loom trace history + repo-wide breaking-change reference scan
role_low = role.lower()
contains(role, "./loom trace")
contains(role, "traced=yes")
for word in ("test", "config", "asset", "reference", "breaking"):
    assert word in role_low, f"expected {word!r} in role:\n{role}"
# Role: Design owns architecture/contracts/entrypoints and is explicitly not an exhaustive file list
for word in ("architecture", "contract", "entrypoint", "exhaustive"):
    assert word in role_low, f"expected {word!r} in role:\n{role}"

# Requirement template: Trace and Design guidance comments reflect the same split
trace_low = trace_tpl.lower()
contains(trace_tpl, "./loom trace")
for word in ("breaking", "reference", "test", "config", "asset"):
    assert word in trace_low, f"expected {word!r} in Trace template:\n{trace_tpl}"

design_low = design_tpl.lower()
for word in ("architecture", "entrypoint", "exhaustive"):
    assert word in design_low, f"expected {word!r} in Design template:\n{design_tpl}"

# Entry guide stays aligned
guide_low = guide.lower()
contains(guide, "./loom trace")
for word in ("reference", "breaking", "architecture", "entrypoint"):
    assert word in guide_low, f"expected {word!r} in guide:\n{guide}"

# Project-neutral: no Python, scenarios/, or game-specific player jargon
forbidden = re.compile(r"python|scenarios/|\bplayer\b", re.I)
for label, text in (("role", role), ("trace", trace_tpl), ("design", design_tpl), ("guide", guide)):
    m = forbidden.search(text)
    if m:
        fail(f"non-neutral term {m.group(0)!r} in {label}:\n{text}")
