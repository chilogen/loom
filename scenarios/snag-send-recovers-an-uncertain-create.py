# Scenario: once a create request has an uncertain result, the stable sending outbox recovers its issue by fingerprint and never creates a second one
# Checks: REQ-41 Design "Exact retry lookup and the sending outbox"
# Approved: quantuzo, 2026-11-20
from lib import *
import stat


subprocess.run(["git", "-C", LOOM, "remote", "remove", "origin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
git("-C", LOOM, "remote", "add", "origin", "https://github.com/acme/loom.git")

fake = Path(str(GAME) + ".send-outbox")
fake.mkdir()
state = fake / "state.json"
state.write_text(json.dumps({"remote": False, "creates": 0}))
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys
p = os.environ["GH_STATE"]
s = json.load(open(p))
args = sys.argv[1:]
joined = " ".join(args)
key = os.environ.get("EXPECTED_SOURCE", "")
issue = {
  "number": 31, "html_url": "https://github.com/acme/loom/issues/31",
  "url": "https://api.github.com/repos/acme/loom/issues/31", "state": "open",
  "title": "An uncertain send", "labels": [{"name": "loom:snag"}],
  "body": "<!-- loom-snag:v1\n{\"source_key\":\"" + key + "\"}\n-->\nLoom source: loomsource_" + key
}
is_create = args[:2] == ["issue", "create"] or ("-X" in args and "POST" in args and "issues" in joined)
if is_create:
    s["remote"] = True
    s["creates"] += 1
    json.dump(s, open(p, "w"))
    print("transport ended after GitHub accepted the issue", file=sys.stderr)
    raise SystemExit(1)
if "search/issues" in joined:
    items = [issue] if s["remote"] and "in:body" in joined else []
    print(json.dumps({"total_count": len(items), "incomplete_results": False, "items": items}))
elif "/issues/31" in joined:
    print(json.dumps(issue))
elif "since" in joined and s["remote"]:
    print(json.dumps([issue]))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
base_env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_STATE": str(state), "LOOM_GATE_BY": "quantuzo"}

snag = loom("new", "snag", "An uncertain send").split()[0]
for section, text in {
    "doing": "Handing a framework gap upstream.", "need": "A single issue.",
    "tried": "The create response was lost.", "gap": "Retry could duplicate it.",
    "proposal": "Use a stable sending outbox.", "accept": "Only one issue exists after retry.",
}.items():
    loom("write", snag, section, input=text)

# The first request is accepted remotely but its response is uncertain.
out = refused(loom, "snag", "send", snag, env=base_env)
contains(out.lower(), "uncertain")
shown = loom("show", snag)
contains(shown, "status: sending")
contains(shown, "send_phase: dispatched")
source_key = next(line.split(":", 1)[1].strip() for line in shown.splitlines() if line.startswith("source_key:"))

# Search indexing/recovery sees the same source key; retry completes locally and sends no POST.
env = dict(base_env, EXPECTED_SOURCE=source_key)
loom("snag", "send", snag, env=env)
shown = loom("show", snag)
contains(shown, "status: sent")
contains(shown, "https://github.com/acme/loom/issues/31")
assert json.loads(state.read_text())["creates"] == 1, state.read_text()

