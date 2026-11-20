# Scenario: dev owns scenario approval but no storage convention: without a provider every generated instruction explicitly says ledger-only and forbids materialized artifacts; enabling a provider makes its reference, workspace/main lifecycle and runner appear consistently in AGENTS, the developer role, the entry guide and requirement guidance, while an incomplete or unsafe provider contract is invalid
# Checks: REQ-42 Design 4 "dev defines and consumes the scenario capability" and 7 "Generated guidance and enforcement come from the same resolved provider"
from lib import *

plain = Path(str(GAME) + ".scenario-provider")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)
loom("new", "requirement", "reflect a spell")


def guidance():
    return "\n".join(
        [
            Path("AGENTS.md").read_text(),
            loom("role", "developer"),
            loom("guide", "loom"),
            loom("show", "REQ-1", "scenarios"),
        ]
    )


# Absence is an explicit no-artifact contract, never permission to invent a directory.
text = guidance()
contains(text, "ledger-only")
contains(text.lower(), "do not materialize")
absent(text, "scenarios/todo")
inventory = loom("modules")
contains(inventory, "scenario")
contains(inventory, "ledger-only")

# A technology module supplies the complete storage and acceptance contract.
m = Path("project/extensions/unity-scenarios")
m.mkdir(parents=True)
write(
    m / "module.toml",
    'name = "unity-scenarios"\nversion = "0.1.0"\nsummary = "Unity acceptance scenarios"\n'
    'requires = ["dev"]\n\n[[provides]]\ncapability = "scenario"\n'
    'contract = { reference = "file-name", draft = "Assets/Tests/Scenarios/Todo", '
    'active = "Assets/Tests/Scenarios", runner = "unity -runTests -testPlatform PlayMode", '
    'approval_preserving_move = "draft-to-active", main = "active-only" }\n',
)
loom("sync")
text = guidance()
for need in (
    "unity-scenarios",
    "file-name",
    "Assets/Tests/Scenarios/Todo",
    "Assets/Tests/Scenarios",
    "unity -runTests -testPlatform PlayMode",
    "ledger",
    "main",
):
    contains(text, need)
inventory = loom("modules")
for need in ("scenario", "unity-scenarios", "dev", "active"):
    contains(inventory, need)
loom("check")

# Guidance and validation read the same declaration; an unsafe lifecycle cannot remain prose-only.
p = m / "module.toml"
p.write_text(p.read_text().replace('draft = "Assets/Tests/Scenarios/Todo"', 'draft = "../outside"'))
problem = refused(loom, "check")
contains(problem, "unity-scenarios")
contains(problem, "../outside")
