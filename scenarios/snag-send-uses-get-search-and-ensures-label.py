# Scenario: loom snag send queries search/issues with GET and ensures the loom:snag label exists before creating an issue
# Checks: FIX-27; REQ-41 Design "Sending and deduplication"
from lib import *
import stat
import urllib.parse


subprocess.run(["git", "-C", LOOM, "remote", "remove", "origin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
git("-C", LOOM, "remote", "add", "origin", "https://github.com/acme/loom.git")

fake = Path(str(GAME) + ".send-get-label")
fake.mkdir()
state_path = fake / "state.json"
state_path.write_text(json.dumps({"labels": [], "calls": [], "created": []}))
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, sys, urllib.parse

p = os.environ["GH_STATE"]
with open(p) as f:
    s = json.load(f)

args = sys.argv[1:]
s["calls"].append(args)

def save():
    with open(p, "w") as f:
        json.dump(s, f)

def api_method(argv):
    explicit = None
    has_field = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-X", "--method") and i + 1 < len(argv):
            explicit = argv[i + 1].upper()
            i += 2
            continue
        if a.startswith("--method="):
            explicit = a.split("=", 1)[1].upper()
        elif a.startswith("-X") and len(a) > 2:
            explicit = a[2:].upper()
        elif a in ("-f", "-F", "--raw-field", "--field", "--input"):
            has_field = True
            i += 2
            continue
        elif a.startswith(("-f=", "-F=", "--raw-field=", "--field=", "--input=")):
            has_field = True
        i += 1
    if explicit:
        return explicit
    return "POST" if has_field else "GET"

def api_fields(argv):
    fields = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-f", "-F", "--raw-field", "--field") and i + 1 < len(argv):
            k, _, v = argv[i + 1].partition("=")
            fields[k] = v
            i += 2
            continue
        if a == "--input" and i + 1 < len(argv):
            if argv[i + 1] == "-":
                data = json.loads(sys.stdin.read() or "{}")
                if isinstance(data, dict):
                    fields.update(data)
            i += 2
            continue
        i += 1
    return fields

if args[:1] == ["api"]:
    joined = " ".join(args)
    method = api_method(args[1:])
    if "search/issues" in joined:
        if method != "GET":
            save()
            print("gh: Not Found (HTTP 404)", file=sys.stderr)
            raise SystemExit(1)
        save()
        print(json.dumps({"total_count": 0, "incomplete_results": False, "items": []}))
        raise SystemExit(0)
    if "repos/acme/loom/labels" in joined:
        endpoint = next((a for a in args[1:] if "repos/acme/loom/labels" in a), "")
        tail = endpoint.split("repos/acme/loom/labels", 1)[1].split("?", 1)[0]
        if tail.startswith("/") and len(tail) > 1:
            name = urllib.parse.unquote(tail[1:])
            save()
            if name in s["labels"]:
                print(json.dumps({"name": name}))
                raise SystemExit(0)
            print("gh: Not Found (HTTP 404)", file=sys.stderr)
            raise SystemExit(1)
        if method == "POST":
            name = api_fields(args[1:]).get("name", "")
            if name in s["labels"]:
                save()
                print("gh: Validation Failed (HTTP 422)", file=sys.stderr)
                raise SystemExit(1)
            if name:
                s["labels"].append(name)
            save()
            print(json.dumps({"name": name}))
            raise SystemExit(0)
        save()
        print(json.dumps([{"name": l} for l in s["labels"]]))
        raise SystemExit(0)
    save()
    print(json.dumps([]))
    raise SystemExit(0)

if args[:2] == ["label", "create"]:
    name = None
    i = 2
    while i < len(args):
        a = args[i]
        if a in ("-R", "--repo", "-d", "--description", "-c", "--color"):
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        name = a
        break
    if name in s["labels"] and "--force" not in args and "-f" not in args:
        save()
        print(f"label {name!r} already exists", file=sys.stderr)
        raise SystemExit(1)
    if name and name not in s["labels"]:
        s["labels"].append(name)
    save()
    raise SystemExit(0)

if args[:2] == ["label", "list"]:
    save()
    if "--json" in args:
        print(json.dumps([{"name": l} for l in s["labels"]]))
    else:
        print("\n".join(s["labels"]))
    raise SystemExit(0)

if args[:2] == ["issue", "create"]:
    req_labels = []
    i = 2
    while i < len(args):
        a = args[i]
        if a in ("--label", "-l") and i + 1 < len(args):
            req_labels.extend(x.strip() for x in args[i + 1].split(",") if x.strip())
            i += 2
            continue
        if a.startswith("--label="):
            req_labels.extend(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())
        elif a.startswith("-l="):
            req_labels.extend(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())
        i += 1
    for lbl in req_labels:
        if lbl not in s["labels"]:
            save()
            print(f"could not add label: '{lbl}' not found", file=sys.stderr)
            raise SystemExit(1)
    s["created"].append({"labels": req_labels})
    save()
    print("https://github.com/acme/loom/issues/42")
    raise SystemExit(0)

save()
print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_STATE": str(state_path), "LOOM_GATE_BY": "quantuzo"}

snag = loom("new", "snag", "Fresh upstream repo needs snag handoff").split()[0]
for section, text in {
    "doing": "Sending a snag to a newly configured upstream repository.",
    "need": "Duplicate search and issue creation succeed even before loom:snag exists upstream.",
    "tried": "Ran loom snag send against a GitHub repository.",
    "gap": "Search returned HTTP 404 and issue creation failed on the missing label.",
    "proposal": "Pass -X GET for search/issues and ensure the loom:snag label exists.",
    "accept": "loom snag send searches via GET, ensures loom:snag exists, and creates the issue.",
}.items():
    loom("write", snag, section, input=text)

loom("snag", "send", snag, env=env)
shown = loom("show", snag)
contains(shown, "status: sent")
contains(shown, "issue_url: https://github.com/acme/loom/issues/42")

state = json.loads(state_path.read_text())
searches = [a for a in state["calls"] if "search/issues" in " ".join(a)]
assert searches, state["calls"]
assert "loom:snag" in state["labels"], state
assert len(state["created"]) == 1 and "loom:snag" in state["created"][0]["labels"], state
