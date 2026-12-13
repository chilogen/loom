# Scenario: verify attestation fields cannot be forged via CLI; a verify command that dirties the worktree is refused at submit; rebasing or committing a new candidate invalidates the old attestation and forces fresh verification; non-passing ACCEPT- never grants reuse; and dev stays decoupled with dev:verify-reuse declared cleanly
# Checks: REQ-57 Design 1, 2, 3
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


dirty_cmd = (
    f"{sys.executable} -c "
    f"\"import pathlib; pathlib.Path('game/side_effect.tmp').write_text('dirty\\n')\""
)
clean_cmd = (
    f"{sys.executable} -c "
    f"\"import pathlib; "
    f"p = pathlib.Path({str(counter)!r}); "
    f"p.write_text((p.read_text() if p.is_file() else '') + 'run\\n')\""
)

loom("enable", "playable-acceptance")
set_verify(dirty_cmd)

# Module contract check: dev declares dev:verify-reuse and check passes cleanly.
mods = loom("modules")
contains(mods, "dev:verify-reuse")
loom("check")

rid = loom("new", "requirement", "guard trust").split()[0]
developer = json.loads(loom("order", rid, "--as", "developer"))
de = {"LOOM_ORDER": developer["token"]}
os.chdir(developer["workspace"])
loom("write", rid, "design", input="Keep verify reuse strictly trustworthy.\n", env=de)
loom("write", rid, "scenarios", input="- check-guard — candidate behavior holds\n", env=de)
loom("write", rid, "trace", input="Greenfield: touches no existing files.\n", env=de)
loom("set", rid, "traced=yes", env=de)
loom("set", rid, "design_by=quantuzo", "scenarios_by=quantuzo", env=human)
loom("set", rid, "status=building", env=de)

# 1. A verify command that dirties the worktree cannot produce a clean attestation at submit.
write("game/guard.txt", "v1\n")
git("add", "-A")
git("commit", "-q", "-m", "v1")
dirty_refusal = refused(loom, "acceptance", "submit", rid, env=de)
contains(dirty_refusal.lower(), "clean")
absent(loom("next"), "ACCEPT-")
Path("game/side_effect.tmp").unlink()

# Switch to a clean verify command and commit.
set_verify(clean_cmd)
first_commit = git("rev-parse", "HEAD").strip()

# 2. Submit verifies cleanly (run 1), but a failed ACCEPT- cannot land or grant reuse.
acc1 = loom("acceptance", "submit", rid, env=de).split()[0]
assert run_count() == 1, f"expected 1 verify run, got {run_count()}"

# 3. Attestation fields are fixed from draft on: CLI cannot forge or overwrite them.
forged_set = refused(loom, "set", acc1, "verify_commit=deadbeef0000", env=de)
contains(forged_set.lower(), "fixed")
forged_new = refused(
    loom,
    "new",
    "acceptance",
    "forged",
    "--from",
    rid,
    "--set",
    f"verify_commit={first_commit}",
    env=de,
)
contains(forged_new.lower(), "fixed")

review1 = json.loads(loom("order", acc1, "--as", "play-acceptor"))
ae1 = {"LOOM_ORDER": review1["token"]}
loom("add", acc1, "assessment", "scenario=check-guard", "outcome=fail", "observation=needs fix", env=ae1)
loom("set", acc1, "status=failed", env=ae1)
contains(refused(loom, "set", rid, "status=done", env=de).lower(), "failed")
# Verify ran during the refused done attempt because failed ACCEPT- does not grant reuse.
assert run_count() == 2, f"expected verify to re-run when ACCEPT- failed, got {run_count()}"

# 4. Submit a passing candidate, then move main and rebase so HEAD changes: old attestation is stale.
write("game/guard.txt", "v2\n")
git("add", "-A")
git("commit", "-q", "-m", "v2")
acc2 = loom("acceptance", "submit", rid, env=de).split()[0]
assert run_count() == 3, f"expected 3 verify runs, got {run_count()}"
review2 = json.loads(loom("order", acc2, "--as", "play-acceptor"))
ae2 = {"LOOM_ORDER": review2["token"]}
loom("add", acc2, "assessment", "scenario=check-guard", "outcome=pass", "observation=looks good", env=ae2)
loom("set", acc2, "status=passed", env=ae2)

# Advance main in the primary repo and bring the requirement branch up to date (new commit hash).
os.chdir(GAME)
write("game/other.txt", "main moved\n")
git("add", "game/other.txt")
git("commit", "-q", "-m", "advance main")
os.chdir(developer["workspace"])
loom("enter", rid)
rebased_commit = git("rev-parse", "HEAD").strip()
assert rebased_commit != first_commit

# Rebased HEAD cannot reuse acc2's attestation; done is refused as stale.
stale = refused(loom, "set", rid, "status=done", env=de)
contains(stale.lower(), "stale")
# Because acc2's commit no longer matches HEAD, verify ran fresh instead of reusing acc2.
assert run_count() == 4, f"expected verify to run fresh on rebased commit, got {run_count()}"

# Re-submitting the rebased commit runs verify fresh (run 5), and passing + done reuses it (still 5).
acc3 = loom("acceptance", "submit", rid, env=de).split()[0]
assert run_count() == 5, f"expected 5 verify runs after re-submit, got {run_count()}"
review3 = json.loads(loom("order", acc3, "--as", "play-acceptor"))
ae3 = {"LOOM_ORDER": review3["token"]}
loom("add", acc3, "assessment", "scenario=check-guard", "outcome=pass", "observation=passes after rebase", env=ae3)
loom("set", acc3, "status=passed", env=ae3)
loom("set", rid, "status=done", env=de)
assert run_count() == 5, f"expected done to reuse acc3 attestation on rebased commit, got {run_count()}"
