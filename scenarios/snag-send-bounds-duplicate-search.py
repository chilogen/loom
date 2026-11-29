# Scenario: sending a snag uses bounded directed GitHub searches, shows scored candidates without creating, and links only the issue a human chooses
# Checks: REQ-41 Design "Sending and deduplication"
# Approved: quantuzo, 2026-11-20
from lib import *
import stat


subprocess.run(["git", "-C", LOOM, "remote", "remove", "origin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
git("-C", LOOM, "remote", "add", "origin", "https://github.com/acme/loom.git")

fake = Path(str(GAME) + ".send-search")
fake.mkdir()
log = fake / "calls"
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(os.environ["GH_LOG"], "a") as f:
    f.write(json.dumps(args) + "\n")
joined = " ".join(args)
issue = {
  "number": 17, "html_url": "https://github.com/acme/loom/issues/17",
  "url": "https://api.github.com/repos/acme/loom/issues/17", "state": "open",
  "title": "Setup does not import an upstream snag issue",
  "body": "<!-- loom-snag:v1\n{\"source_key\":\"11111111-1111-4111-8111-111111111111\"}\n-->\nLoom source: loomsource_11111111-1111-4111-8111-111111111111",
  "labels": [{"name": "loom:snag"}]
}
if "search/issues" in joined:
    items = [] if "in:body" in joined else [issue]
    print(json.dumps({"total_count": len(items), "incomplete_results": False, "items": items}))
elif "/issues/17" in joined:
    print(json.dumps(issue))
elif args[:2] == ["issue", "create"] or ("-X" in args and "POST" in args):
    print("https://github.com/acme/loom/issues/99")
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_LOG": str(log), "LOOM_GATE_BY": "quantuzo"}

snag = loom("new", "snag", "Setup does not import upstream snag issues").split()[0]
for section, text in {
    "doing": "Entering the framework repository to work.",
    "need": "Receive a snag handed over through GitHub.",
    "tried": "Ran setup; no received snag appeared.",
    "gap": "The downstream and upstream ledgers are disconnected.",
    "proposal": "Synchronize the issue into a received snag.",
    "accept": "Setup imports the issue once without reading engine source.",
}.items():
    loom("write", snag, section, input=text)

out = refused(loom, "snag", "send", snag, env=env)
contains(out, "https://github.com/acme/loom/issues/17")
contains(out.lower(), "score")
calls = [json.loads(line) for line in log.read_text().splitlines()]
searches = [a for a in calls if "search/issues" in " ".join(a)]
assert 1 <= len(searches) <= 5, searches
assert not any(a[:2] == ["issue", "create"] or ("-X" in a and "POST" in a) for a in calls), calls
assert not any("state=all" in " ".join(a) for a in calls), calls

loom("snag", "send", snag, "--link", "https://github.com/acme/loom/issues/17", env=env)
shown = loom("show", snag)
contains(shown, "status: sent")
contains(shown, "issue_url: https://github.com/acme/loom/issues/17")

