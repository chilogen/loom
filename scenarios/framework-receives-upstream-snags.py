# Scenario: the framework repository configures snag intake in loom.toml and ./loom setup receives open loom:snag issues from chilogen/loom into .ledger/pipeline/snags/
# Checks: REQ-41 Wanted "intake it here", Design "Receiving at the working-state boundary"
from lib import *
import stat
import tomllib


fw = Path(str(GAME) + ".framework.snag-intake")
copy_source(LOOM, fw)
os.chdir(fw)
write("loom.lock", ". latest\n")
Path("VERSION").unlink(missing_ok=True)
shutil.rmtree("records", ignore_errors=True)
git("init", "-q", "-b", "main")
git("add", "-A")
git("commit", "-q", "-m", "framework")
git("tag", "-a", "v0.1.0", "-m", "first version")
os.environ["XDG_CACHE_HOME"] = str(GAME) + ".machine"

fake = Path(str(GAME) + ".fake-gh")
fake.mkdir()
log = fake / "calls"
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
joined = " ".join(args)
with open(os.environ["GH_LOG"], "a") as f:
    f.write(json.dumps(args) + "\n")
if "repos/chilogen/loom/issues" in joined:
    assert "state=open" in joined, joined
    assert "labels=loom%3Asnag" in joined or "labels=loom:snag" in joined, joined
    print(json.dumps([{
        "number": 42,
        "html_url": "https://github.com/chilogen/loom/issues/42",
        "url": "https://api.github.com/repos/chilogen/loom/issues/42",
        "state": "open",
        "title": "downstream snag report",
        "updated_at": "2026-11-29T06:00:00Z",
        "labels": [{"name": "loom:snag"}],
        "body": '<!-- loom-snag:v1\n{"source_key":"11111111-1111-4111-8111-111111111142"}\n-->\nLoom source: loomsource_11111111-1111-4111-8111-111111111142\n',
    }]))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)

env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_LOG": str(log)}
loom("setup", env=env)

cfg = tomllib.loads((fw / "loom.toml").read_text())
snag_repo = cfg.get("module", {}).get("core", {}).get("snag_repo", "")
assert snag_repo == "chilogen/loom", f"expected [module.core] snag_repo = 'chilogen/loom' in loom.toml, got {snag_repo!r}"

assert log.exists(), "expected ./loom setup to invoke gh to receive upstream snag issues"
calls = [json.loads(line) for line in log.read_text().splitlines()]
assert any("repos/chilogen/loom/issues" in " ".join(c) for c in calls), f"expected gh call for repos/chilogen/loom/issues, got {calls!r}"

expected_id = "SNAG-11111111-1111-4111-8111-111111111142"
snag_files = list((fw / ".ledger/pipeline/snags").glob(f"*{expected_id}*.md"))
assert snag_files, f"expected received {expected_id} file in .ledger/pipeline/snags/, found {list((fw / '.ledger/pipeline/snags').glob('*'))}"

shown = loom("show", expected_id)
contains(shown, "direction: received")
contains(shown, "https://github.com/chilogen/loom/issues/42")
contains(shown, "downstream snag report")
