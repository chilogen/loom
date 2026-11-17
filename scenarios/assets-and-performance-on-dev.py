# Scenario: asset-pipeline, perf-budget and release-assets work on dev: an asset requested for a requirement is produced only after the art direction is confirmed, needs its generation record and a license, and is approved only by a human at the art gate; a build over the performance budget can't become ready, one within it can; an asset pushed to the store (local directory backend) is pulled into the workspace an order prepares
# Checks: REQ-35 Design 5 "asset-pipeline, perf-budget and release-assets stay, requiring only what they use … attached at the four points"
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
store = Path(f"{GAME}.assets")
p = Path("loom.toml")
p.write_text(p.read_text() + "\n[module.release-assets]\nbackend = \"dir\"\n"
             f"dir = \"{store}\"\n\n[module.perf-budget]\ncommand = \"cat {GAME}.metrics.json\"\n")
for name in ("playtest-kit", "asset-pipeline", "perf-budget", "release-assets"):
    loom("enable", name)
enabled = {l.split()[1] for l in loom("modules").splitlines() if l.startswith("●")}
assert enabled == {"core", "dev", "game-dev", "playtest-kit", "asset-pipeline", "perf-budget", "release-assets"}, enabled
loom("assets", "init")
write("project/perf-budget.toml", "frame_ms_p95_max = 16.7\n")
git("add", "-A")
git("commit", "-q", "-m", "asset and performance capabilities")

# An asset for a requirement, through the art direction and the art gate.
hero = loom("new", "requirement", "a hero sprite").split()[0]
asset = loom("new", "asset", "hero sprite", "--from", hero).split()[0]
contains(refused(loom, "set", asset, "status=producing"), "art-direction")
art = Path("project/art-direction.md")
art.write_text(art.read_text().replace("status: draft", "status: confirmed")
               .replace("confirmed_by:", "confirmed_by: quantuzo", 1))
git("commit", "-q", "-m", "art direction confirmed", "--", str(art))
loom("set", asset, "status=producing")
write("assets/hero.png", "PNG pixels of the hero\n")
loom("set", asset, "type=sprite", "source=ai-generated", "files=[assets/hero.png]", "status=review")
contains(refused(loom, "check"), "Generation record")
loom("write", asset, "generation", input="model sprite-gen 2, prompt: a knight in teal, seed 7\n")
loom("check")
contains(refused(loom, "set", asset, "status=approved"), "approved_by")
contains(refused(loom, "set", asset, "approved_by=quantuzo", "status=approved", env=human), "license")
contains(loom("show", asset), "status: review")
loom("set", asset, "license=CC0", "status=approved", env=human)
contains(loom("show", asset), "status: approved")

# The asset file goes to the store; the manifest goes into git.
loom("assets", "push")
git("add", "-A")
git("commit", "-q", "-m", "hero sprite")
assert "assets/hero.png" not in git("ls-files"), "the asset file itself went into git"
loom("check")

# The performance budget decides whether a build can become ready.
commit = git("rev-parse", "main").strip()
build = loom("new", "build", "v0.1.0").split()[0]
write(f"{GAME}.metrics.json", '{"frame_ms_p95": 31.0}\n')
contains(refused(loom, "set", build, f"commit={commit}", "status=ready"), "frame_ms_p95")
contains(loom("show", build), "status: building")
write(f"{GAME}.metrics.json", '{"frame_ms_p95": 12.5}\n')
loom("set", build, f"commit={commit}", "status=ready")

# A newly prepared workspace has the asset, pulled from the store.
id = loom("new", "requirement", "hero idle animation").split()[0]
order = json.loads(loom("order", id, "--as", "developer"))
pulled = Path(order["workspace"]) / "assets/hero.png"
assert pulled.is_file(), "the asset wasn't pulled into the new workspace"
assert pulled.read_text() == "PNG pixels of the hero\n"
