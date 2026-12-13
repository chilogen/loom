# Scenario: with playable-acceptance enabled and [module.dev] verify configured, a failing verify refuses `./loom acceptance submit` with no ACCEPT- created; a passing verify runs once at submit, records a trusted attestation on ACCEPT- (surfaced in acceptor context), and landing the exact same clean commit reuses it without running verify again
# Checks: REQ-57 Design 1, 2, 3, 4
from lib import *

human = {"LOOM_GATE_BY": "quantuzo"}
counter = Path(str(GAME) + ".verify-runs")


def set_verify(cmd):
    p = Path("loom.toml")
    lines = p.read_text().splitlines()
    out = []
    in_dev = False
    replaced = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("["):
            if in_dev and not replaced:
                out.append(f"verify = {json.dumps(cmd)}")
                replaced = True
            in_dev = stripped == "[module.dev]"
            out.append(line)
        elif in_dev and stripped.startswith("verify"):
            out.append(f"verify = {json.dumps(cmd)}")
            replaced = True
        else:
            out.append(line)
    if not replaced:
        if not in_dev:
            out.append("")
            out.append("[module.dev]")
        out.append(f"verify = {json.dumps(cmd)}")
    p.write_text("\n".join(out) + "\n")
    git("add", "-A")
    git("commit", "-q", "-m", "configure verify")


def run_count():
    return len(counter.read_text().splitlines()) if counter.is_file() else 0


verify_cmd = (
    f"{sys.executable} -c "
    f"\"import pathlib, sys; "
    f"p = pathlib.Path({str(counter)!r}); "
    f"p.write_text((p.read_text() if p.is_file() else '') + 'run\\n'); "
    f"ok = pathlib.Path('game/ready.txt').is_file() and 'ok' in pathlib.Path('game/ready.txt').read_text(); "
    f"print('verify-failed' if not ok else 'verify-ok'); "
    f"sys.exit(0 if ok else 1)\""
)

loom("enable", "playable-acceptance")
set_verify(verify_cmd)

rid = loom("new", "requirement", "ready state").split()[0]
developer = json.loads(loom("order", rid, "--as", "developer"))
de = {"LOOM_ORDER": developer["token"]}
os.chdir(developer["workspace"])
loom("write", rid, "design", input="Game enters ready state cleanly.\n", env=de)
loom(
    "write",
    rid,
    "scenarios",
    input="- enter-ready — starting the game reaches the ready state\n",
    env=de,
)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", rid, "traced=yes", env=de)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de)

# Failing verify refuses submit cleanly and creates no ACCEPT- deliverable.
write("game/ready.txt", "failing\n")
git("add", "-A")
git("commit", "-q", "-m", "broken candidate")
bad = refused(loom, "acceptance", "submit", rid, env=de)
contains(bad, "verify-failed")
assert run_count() == 1, f"expected 1 verify run, got {run_count()}"
absent(loom("next"), "ACCEPT-")

# Fixing the candidate lets submit run verify once and record the trusted attestation on ACCEPT-.
write("game/ready.txt", "ok\n")
git("add", "-A")
git("commit", "-q", "-m", "working candidate")
candidate = git("rev-parse", "HEAD").strip()
acc = loom("acceptance", "submit", rid, env=de).split()[0]
assert run_count() == 2, f"expected 2 verify runs after submit, got {run_count()}"

acc_overview = loom("show", acc)
for expected in (
    f"verify_commit: {candidate}",
    "verify_exit: 0",
    "verify_clean: yes",
    "verify_host:",
    "verify_at:",
):
    contains(acc_overview, expected)

# Play-acceptor context surfaces the submit-time verification.
review = json.loads(loom("order", acc, "--as", "play-acceptor"))
ae = {"LOOM_ORDER": review["token"]}
contains(review["context"], candidate)
contains(review["context"], "verify")
loom("add", acc, "assessment", "scenario=enter-ready", "outcome=pass", "observation=reached ready state", env=ae)
loom("set", acc, "status=passed", env=ae)

# Landing the exact same clean commit reuses the trusted attestation without re-running verify.
loom("set", rid, "status=done", env=de)
assert run_count() == 2, f"expected verify not to re-run on done, got {run_count()}"

os.chdir(GAME)
contains(loom("show", rid), "status: done")
results = loom("show", rid, "results")
contains(results, acc)
contains(results, candidate[:12])
contains(results.lower(), "reused")
