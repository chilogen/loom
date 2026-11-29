# Scenario: setup bootstraps only open snag issues, then receives changed issues through an overlapping watermark that advances only after the whole ledger write succeeds
# Checks: REQ-41 Design "Receiving at the working-state boundary"
# Approved: quantuzo, 2026-11-20
from lib import *
import stat


fake = Path(str(GAME) + ".receive-watermark")
fake.mkdir()
phase = fake / "phase"
phase.write_text("bootstrap")
log = fake / "calls"
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
joined = " ".join(args)
with open(os.environ["GH_LOG"], "a") as f:
    f.write(json.dumps(args) + "\n")
phase = open(os.environ["GH_PHASE"]).read().strip()
def issue(n, title):
    uid = f"{n:08x}-0000-4000-8000-00000000000{n}"
    return {"number": n, "html_url": f"https://github.com/acme/loom/issues/{n}",
            "url": f"https://api.github.com/repos/acme/loom/issues/{n}", "state": "open",
            "title": title, "updated_at": f"2026-11-20T00:0{n}:00Z",
            "labels": [{"name": "loom:snag"}],
            "body": "<!-- loom-snag:v1\n{\"source_key\":\"%s\"}\n-->" % uid}
if phase == "fail" and "issues" in joined:
    print("temporary network failure", file=sys.stderr)
    raise SystemExit(1)
if "issues" in joined:
    assert "pulls" not in joined
    if phase == "bootstrap":
        assert "state=open" in joined and "since" not in joined, joined
        print(json.dumps([issue(1, "first open snag")]))
    else:
        assert "state=all" in joined and "since" in joined, joined
        print(json.dumps([issue(1, "first open snag updated"), issue(2, "second open snag")]))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)

config = Path("loom.toml")
config.write_text(config.read_text() + '\n[module.core]\nsnag_repo = "acme/loom"\nsnag_label = "loom:snag"\n')
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_PHASE": str(phase), "GH_LOG": str(log)}

snag1 = "SNAG-00000001-0000-4000-8000-000000000001"
snag2 = "SNAG-00000002-0000-4000-8000-000000000002"
snag3 = "SNAG-00000003-0000-4000-8000-000000000003"

loom("setup", env=env)
first = loom("show", snag1)
contains(first, "direction: received")
contains(first, "https://github.com/acme/loom/issues/1")

phase.write_text("fail")
refused(loom, "setup", env=env)
failed_calls = [json.loads(x) for x in log.read_text().splitlines()]
failed_since = [next((v for v in a if "since=" in v), " ".join(a)) for a in failed_calls if "since" in " ".join(a)][-1]

phase.write_text("incremental")
loom("setup", env=env)
successful_calls = [json.loads(x) for x in log.read_text().splitlines()]
successful_since = [next((v for v in a if "since=" in v), " ".join(a)) for a in successful_calls if "since" in " ".join(a)][-1]
assert successful_since == failed_since, (failed_since, successful_since)
contains(loom("show", snag1), "first open snag updated")
contains(loom("show", snag2), "https://github.com/acme/loom/issues/2")
contains(refused(loom, "show", snag3), f"no {snag3}")
