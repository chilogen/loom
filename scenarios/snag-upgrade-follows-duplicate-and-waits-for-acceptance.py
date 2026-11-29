# Scenario: upgrade follows a duplicate issue to its fixed outcome, verifies the fixing commit is in the locked engine, and still waits for a human to judge the downstream snag's Acceptance
# Checks: REQ-41 Design "Upgrade reconciles the downstream end" and decided Q-5
# Approved: quantuzo, 2026-11-20
from lib import *
import stat


root = Path(str(GAME) + ".downstream-outcome")
source = root / "engine"
copy_source(LOOM, source)
(source / "VERSION").unlink(missing_ok=True)
git("-C", source, "init", "-q", "-b", "main")
git("-C", source, "add", "-A")
git("-C", source, "commit", "-qm", "engine before the snag fix")
git("-C", source, "tag", "-a", "v0.1.0", "-m", "before")
project = root / "project"
command([sys.executable, source / "loom.py", "init", project])
os.chdir(project)
os.environ["XDG_CACHE_HOME"] = str(root / "cache")

reported = "https://github.com/acme/loom/issues/11"
terminal = "https://github.com/acme/loom/issues/22"
snag = loom("new", "snag", "downstream waits for the upstream fix").split()[0]
for section, text in {
    "doing": "Using the engine in this downstream project.", "need": "The missing behavior.",
    "tried": "Followed the upstream issue.", "gap": "The project still needs verification.",
    "proposal": "Upgrade to the fixing release.", "accept": "The original downstream operation now succeeds.",
}.items():
    loom("write", snag, section, input=text)
loom("set", snag, "direction=reported", f"issue_url={reported}", f"sent_to={reported}", "status=sent",
     env={"LOOM_GATE_BY": "quantuzo"})

# The new version contains a commit tied to the terminal/canonical issue URL.
with (source / "loomkit/__init__.py").open("a") as f:
    f.write("# fixed the canonical snag\n")
git("-C", source, "add", "loomkit/__init__.py")
git("-C", source, "commit", "-qm", "fix canonical snag", "-m", f"Loom-Fixes-Snag: {terminal}")
fix = git("-C", source, "rev-parse", "HEAD").strip()
git("-C", source, "tag", "-a", "v0.2.0", "-m", "fixed")

fake = root / "fake-gh"
fake.mkdir()
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
joined = " ".join(args)
fix = os.environ["FIX_COMMIT"]
reported = "https://github.com/acme/loom/issues/11"
terminal = "https://github.com/acme/loom/issues/22"
def issue(n, url):
    return {"number": n, "html_url": url, "url": "https://api.github.com/repos/acme/loom/issues/%d" % n,
            "state": "closed", "title": "snag", "labels": [{"name": "loom:snag"}],
            "body": "<!-- loom-snag:v1\n{\"source_key\":\"%08x-0000-4000-8000-0000000000%02d\"}\n-->" % (n, n)}
if joined.endswith("/issues/11/comments"):
    print(json.dumps([{"html_url": reported + "#issuecomment-1", "body":
      '<!-- loom-snag-outcome:v1\n{"outcome":"duplicate","canonical":"' + terminal + '"}\n-->'}]))
elif joined.endswith("/issues/22/comments"):
    print(json.dumps([{"html_url": terminal + "#issuecomment-2", "body":
      '<!-- loom-snag-outcome:v1\n{"outcome":"fixed","version":"v0.2.0","commit":"' + fix + '","requirement":"REQ-9"}\n-->'}]))
elif "/issues/11" in joined:
    print(json.dumps(issue(11, reported)))
elif "/issues/22" in joined:
    print(json.dumps(issue(22, terminal)))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "FIX_COMMIT": fix}

loom("upgrade", env=env)
shown = loom("show", snag)
contains(shown, "status: sent")
contains(shown, terminal)
contains(shown, "v0.2.0")
contains(shown, fix)
card = loom("next", "human", "--json")
contains(card, snag)
contains(card, "The original downstream operation now succeeds.")
contains(card, fix)

loom("set", snag, "status=fixed", "resolved_by=quantuzo",
     env={"LOOM_GATE_BY": "quantuzo"})
contains(loom("show", snag), "status: fixed")
