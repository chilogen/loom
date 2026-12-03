# Scenario: playable-acceptance documents the canonical scenario reference format with an example, fails fast at requirement:building and acceptance submit on unreadable or duplicate scenario references instead of waiting until verdict time, and lists canonical scenario=<ref> keys in the play-acceptor context
# Checks: FIX-26; REQ-46 Design "The approved requirement is the only acceptance basis" and "A verdict is structured evidence"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}

# A requirement that already entered building with unreadable scenarios before playable-acceptance was enabled
# must still fail fast at acceptance submit rather than after a full playtest.
legacy = loom("new", "requirement", "legacy unreadable scenarios").split()[0]
legacy_order = json.loads(loom("order", legacy, "--as", "developer"))
le = {"LOOM_ORDER": legacy_order["token"]}
os.chdir(legacy_order["workspace"])
loom("write", legacy, "design", input="Legacy requirement design.\n", env=le)
loom(
    "write",
    legacy,
    "scenarios",
    input="- **改变施力方向**\u3000把推进器固定在车尾中线，启动后小车向前移动。\n",
    env=le,
)
loom("write", legacy, "trace", input="Greenfield: touches no existing files.\n", env=le)
loom("set", legacy, "traced=yes", env=le)
loom("set", legacy, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", legacy, "status=building", env=le)
write("game/legacy.txt", "candidate\n")
git("add", "-A")
git("commit", "-q", "-m", "legacy candidate")
os.chdir(GAME)

loom("enable", "playable-acceptance")
git("add", "-A")
git("commit", "-q", "-m", "enable playable acceptance")

# Guidance in AGENTS.md states the canonical format with an example.
agents_md = (GAME / "AGENTS.md").read_text(encoding="utf-8")
contains(agents_md, "- <reference>: <behavior>")

# Fail-fast at acceptance submit for already-building requirement with unreadable scenarios.
os.chdir(legacy_order["workspace"])
git("merge", "-q", "main")
submit_err = refused(loom, "acceptance", "submit", legacy, env=le)
contains(submit_err, "- <reference>: <behavior>")
absent(loom("board"), "ACCEPT-")
os.chdir(GAME)

# Fail-fast at requirement:building on unreadable Chinese bold+space scenario lines.
rid = loom("new", "requirement", "推进器方向与重置").split()[0]
developer = json.loads(loom("order", rid, "--as", "developer"))
de = {"LOOM_ORDER": developer["token"]}
os.chdir(developer["workspace"])
loom("write", rid, "design", input="推进器提供推力，重置后可继续操作小车。\n", env=de)
loom(
    "write",
    rid,
    "scenarios",
    input="- **改变施力方向**\u3000把推进器固定在车尾中线，启动后小车向前移动。\n"
    "- **重置小车位置** 点击重置后，小车回到起点并保持可操作。\n",
    env=de,
)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", rid, "traced=yes", env=de)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
build_err = refused(loom, "set", rid, "status=building", env=de)
contains(build_err, "- <reference>: <behavior>")
contains(loom("show", rid), "status: wanted")

# Fail-fast at requirement:building on duplicate scenario references.
loom(
    "write",
    rid,
    "scenarios",
    input="- reset-cart: 第一次重置回到起点\n"
    "- reset-cart: 第二次重置保持可操作\n",
    env=de,
)
loom("set", rid, "scenarios_by=quantuzo", env=human)
dup_err = refused(loom, "set", rid, "status=building", env=de)
for text in ("duplicate", "reset-cart"):
    contains(dup_err.lower(), text)
contains(loom("show", rid), "status: wanted")

# With canonical scenario references, building succeeds, acceptor context prints exact scenario=<ref> keys, and the requirement lands.
loom(
    "write",
    rid,
    "scenarios",
    input="- change-thrust: 把推进器固定在车尾中线，启动后小车向前移动\n"
    "- reset-cart: 点击重置后，小车回到起点并保持可操作\n",
    env=de,
)
loom("set", rid, "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de)
write("game/thruster.txt", "moves forward and reset keeps input active\n")
git("add", "-A")
git("commit", "-q", "-m", "thruster candidate")

acceptance = loom("acceptance", "submit", rid, env=de).split()[0]
review = json.loads(loom("order", acceptance, "--as", "play-acceptor"))
for key in ("scenario=change-thrust", "scenario=reset-cart"):
    contains(review["context"], key)
ae = {"LOOM_ORDER": review["token"]}
loom("add", acceptance, "assessment", "scenario=change-thrust", "outcome=pass", "observation=小车向前移动", env=ae)
loom("add", acceptance, "assessment", "scenario=reset-cart", "outcome=pass", "observation=小车回到起点且可继续操作", env=ae)
loom("set", acceptance, "status=passed", env=ae)
loom("set", rid, "status=done", env=de)
