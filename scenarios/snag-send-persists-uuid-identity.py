# Scenario: snags use consistent UUIDv4 IDs locally (SNAG-<uuid4>) and remotely in the issue marker, upstream titles have no SNAG-* prefix, and send recovers idempotently by UUID
# Checks: REQ-48 Design "1. Consistent UUID snag IDs locally and remotely (id_format = \"uuid\")"
from lib import *
import stat
import uuid


subprocess.run(["git", "-C", LOOM, "remote", "remove", "origin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
git("-C", LOOM, "remote", "add", "origin", "https://github.com/acme/loom.git")

fake = Path(str(GAME) + ".send-uuid")
fake.mkdir()
state_file = fake / "state.json"
state_file.write_text(json.dumps({"created": None, "creates": 0, "fail_once": True}))
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys
p = os.environ["GH_STATE"]
s = json.load(open(p))
args = sys.argv[1:]
joined = " ".join(args)
if args[:2] == ["issue", "create"]:
    stdin_text = sys.stdin.read()
    title = args[args.index("--title") + 1] if "--title" in args else ""
    s["creates"] += 1
    s["created"] = {
        "number": 51,
        "html_url": "https://github.com/acme/loom/issues/51",
        "url": "https://api.github.com/repos/acme/loom/issues/51",
        "state": "open",
        "title": title,
        "body": stdin_text,
        "labels": [{"name": "loom:snag"}],
    }
    fail = s["fail_once"]
    s["fail_once"] = False
    json.dump(s, open(p, "w"))
    if fail:
        print("connection reset after GitHub accepted the issue", file=sys.stderr)
        raise SystemExit(1)
    print(s["created"]["html_url"])
elif "search/issues" in joined:
    assert "label:loom:snag" in joined, f"search must keep label:loom:snag: {joined}"
    items = []
    if s["created"] and "in:body" in joined:
        items = [s["created"]]
    print(json.dumps({"total_count": len(items), "incomplete_results": False, "items": items}))
elif "/issues/51" in joined and s["created"]:
    print(json.dumps(s["created"]))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_STATE": str(state_file), "LOOM_GATE_BY": "quantuzo"}

# Local snag ID is SNAG-<uuid4>, not sequential SNAG-1.
snag = loom("new", "snag", "Export omits module version metadata").split()[0]
assert snag.startswith("SNAG-"), snag
local_uuid = snag.removeprefix("SNAG-")
parsed_uuid = uuid.UUID(local_uuid)
assert parsed_uuid.version == 4, f"expected UUIDv4 in local snag ID, got {snag!r}"
assert snag != "SNAG-1"

for section, text in {
    "doing": "Checking module export output.",
    "need": "Consistent upstream snag identity without SNAG-n collisions.",
    "tried": "Ran loom export and compared fields.",
    "gap": "Upstream snags collided on SNAG-1 across repositories.",
    "proposal": "Use UUIDv4 for both local snag IDs and remote issue markers.",
    "accept": "Local and remote snag IDs share one UUIDv4 and retries recover the same issue once.",
}.items():
    loom("write", snag, section, input=text)

# Derived work can reference a hyphenated UUID snag ID via --from.
req = loom("new", "requirement", "Handle UUID snag references", "--from", snag).split()[0]
contains(loom("show", req), snag)
loom("check")

# First send creates the remote issue (with simulated transport loss) and persists source_key == local_uuid.
out = refused(loom, "snag", "send", snag, env=env)
contains(out.lower(), "uncertain")
shown = loom("show", snag)
source_key = next(line.split(":", 1)[1].strip() for line in shown.splitlines() if line.startswith("source_key:"))
assert source_key == local_uuid, (source_key, local_uuid)
absent(source_key, "ls1_")

created = json.loads(state_file.read_text())["created"]
assert created is not None, "expected issue create to be called"
assert created["title"] == "Export omits module version metadata", created["title"]
absent(created["title"], "SNAG-")
contains(created["body"], f'"source_key":"{local_uuid}"')
contains(created["body"], f"Loom source: loomsource_{local_uuid}")
absent(created["body"], str(GAME.resolve()))

# Retry recovers the issue by UUID without issuing a second create.
loom("snag", "send", snag, env=env)
shown_after = loom("show", snag)
contains(shown_after, "status: sent")
contains(shown_after, "issue_url: https://github.com/acme/loom/issues/51")
assert json.loads(state_file.read_text())["creates"] == 1, state_file.read_text()
