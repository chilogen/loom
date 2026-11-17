# Scenario: a project extension's developer role continues dev's, in ./loom role, in an order's role text and in the role file generated for the harness, under dev's description and model
# Checks: REQ-33 Design 5 "A role continues by name"
# Approved: quantuzo
from lib import *

plain = Path(str(GAME) + ".dev")
command([sys.executable, LOOM / "loom.py", "init", plain, "--practice", "dev"])
os.chdir(plain)

dev_role = (LOOM / "modules/dev/agents/developer.md").read_text()
front, dev_body = dev_role.split("---\n", 2)[1:]
meta = dict(l.split(":", 1) for l in front.splitlines() if ":" in l)
dev_description = meta["description"].strip()
dev_model = meta.get("model", "").strip() or "balanced"
dev_first = next(l for l in dev_body.splitlines() if l.strip())

house = Path("project/extensions/house")
(house / "agents").mkdir(parents=True)
write(house / "module.toml", 'name = "house"\nversion = "0.0.1"\nsummary = "this project\'s own ways"\n')
write(
    house / "agents/developer.md",
    "---\nname: loom-developer\ndescription: House developer, never shown\nmodel: house-model\n---\n"
    "House rule: every page keeps its heading.\n",
)
loom("sync")
git("add", "-A")
git("commit", "-q", "-m", "first")
loom("new", "requirement", "readable page")


def continued(text, where):
    contains(text, dev_first)
    contains(text, "House rule: every page keeps its heading.")
    assert text.index(dev_first) < text.index("House rule"), f"{where}: dev's part comes first\n{text}"
    absent(text, "House developer, never shown")


role = loom("role", "developer")
continued(role, "./loom role")
contains(role, dev_description)

order = json.loads(loom("order", "REQ-1", "--as", "developer"))
continued(order["role"], "order role")
assert order["model"] == dev_model, order["model"]

generated = Path(".claude/agents/loom-developer.md").read_text()
continued(generated, "harness role file")
contains(generated, f"description: {dev_description}")
