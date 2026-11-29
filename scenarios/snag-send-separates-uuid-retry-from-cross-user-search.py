# Scenario: loom snag send separates exact UUID retry lookup from bounded cross-user title/body duplicate search (keeping label:loom:snag) and creates nothing until the human chooses --link or --create
# Checks: REQ-48 Design "2. Separating exact idempotency from cross-user deduplication (label:loom:snag unchanged)"
from lib import *
import stat
import uuid


subprocess.run(["git", "-C", LOOM, "remote", "remove", "origin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
git("-C", LOOM, "remote", "add", "origin", "https://github.com/acme/loom.git")

other_uuid = str(uuid.uuid4())
fake = Path(str(GAME) + ".send-cross-user")
fake.mkdir()
log = fake / "calls"
gh = fake / "gh"
write(gh, f'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(os.environ["GH_LOG"], "a") as f:
    f.write(json.dumps(args) + "\\n")
joined = " ".join(args)

other_user_issue = {{
    "number": 24,
    "html_url": "https://github.com/acme/loom/issues/24",
    "url": "https://api.github.com/repos/acme/loom/issues/24",
    "state": "open",
    "title": "Workspace setup fails when remote ledger has diverged",
    "body": "<!-- loom-snag:v1\\n{{\\"source_key\\":\\"{other_uuid}\\",\\"source_repo\\":\\"other-project\\"}}\\n-->\\nLoom source: loomsource_{other_uuid}\\n\\nRunning ./loom setup fails to reconcile a diverged remote ledger ref.",
    "labels": [{{"name": "loom:snag"}}],
}}

if "search/issues" in joined:
    assert "label:loom:snag" in joined, f"search must keep label:loom:snag: {{joined}}"
    if "loomsource_" in joined and "in:body" in joined:
        items = []
    else:
        items = [other_user_issue]
    print(json.dumps({{"total_count": len(items), "incomplete_results": False, "items": items}}))
elif "/issues/24" in joined:
    print(json.dumps(other_user_issue))
elif args[:2] == ["issue", "create"]:
    print("https://github.com/acme/loom/issues/88")
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_LOG": str(log), "LOOM_GATE_BY": "quantuzo"}

snag = loom("new", "snag", "Setup fails when remote ledger has diverged").split()[0]
for section, text in {
    "doing": "Initializing a fresh workspace from an upstream project.",
    "need": "Reconcile a diverged remote ledger ref during setup.",
    "tried": "Ran ./loom setup after another teammate pushed to the ledger.",
    "gap": "Setup aborts instead of reconciling the diverged ledger.",
    "proposal": "Fetch and replay local ledger writes cleanly during setup.",
    "accept": "Setup succeeds when the remote ledger ref has diverged.",
}.items():
    loom("write", snag, section, input=text)

# Cross-user search surfaces the existing issue from another user and refuses to auto-create.
out = refused(loom, "snag", "send", snag, env=env)
contains(out, "https://github.com/acme/loom/issues/24")
contains(out.lower(), "score")
contains(out, "--link")
contains(out, "--create")

calls = [json.loads(line) for line in log.read_text().splitlines()]
searches = [a for a in calls if "search/issues" in " ".join(a)]
assert 2 <= len(searches) <= 5, f"expected 1 exact + 1..4 bounded similarity searches, got {len(searches)}: {searches}"
for s in searches:
    contains(" ".join(s), "label:loom:snag")
assert not any(a[:2] == ["issue", "create"] for a in calls), f"must not create when candidate exists: {calls}"

# Explicit --create still works when the human decides this is a distinct issue.
loom("snag", "send", snag, "--create", env=env)
shown = loom("show", snag)
contains(shown, "status: sent")
contains(shown, "issue_url: https://github.com/acme/loom/issues/88")
