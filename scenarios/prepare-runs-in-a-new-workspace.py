# Scenario: dev's prepare setting runs inside the workspace an order prepares; when it fails, the order is refused with its output, nobody is claimed, and once it is fixed the same order goes through and prepare runs there
# Checks: REQ-35 Design 2 "The per-workspace preparation command becomes dev's prepare setting, run when a workspace becomes ready"
from lib import *
import re

where = Path(f"{GAME}.prepared-in")


def prepare(cmd):
    p = Path("loom.toml")
    text = p.read_text().split("[module.dev]")[0].rstrip() + "\n"
    p.write_text(text + f"\n[module.dev]\nprepare = {json.dumps(cmd)}\n")
    git("commit", "-q", "-m", f"prepare: {cmd}", "--", "loom.toml")


id = loom("new", "requirement", "a pause menu").split()[0]

prepare("echo engine-import-failed; exit 1")
contains(refused(loom, "order", id, "--as", "developer"), "engine-import-failed")
out = loom("show", id)
contains(out, "status: wanted")
assert re.search(r"^owner: *$", out, re.M), out

prepare(f'pwd > "{where}"')
order = json.loads(loom("order", id, "--as", "developer"))
assert where.is_file(), "prepare didn't run"
assert Path(where.read_text().strip()).resolve() == Path(order["workspace"]).resolve(), \
    (where.read_text(), order["workspace"])
assert not re.search(r"^owner: *$", loom("show", id), re.M), "the order didn't claim"
loom("check")
