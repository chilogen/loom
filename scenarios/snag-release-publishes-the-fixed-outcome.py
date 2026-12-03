# Scenario: a landing commit may fix several snag issues, and one release publishes a separate versioned outcome for every issue fixed by all commits it contains
# Checks: REQ-41 Design "Landing records the fix; release publishes it"
# Approved: quantuzo, 2026-11-20
from lib import *
import stat


framework("snag-release")
verify("true")

fake = Path(str(GAME) + ".release-outcome")
fake.mkdir()
log = fake / "calls"
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import json, os, re, sys
args = sys.argv[1:]
body = sys.stdin.read()
with open(os.environ["GH_LOG"], "a") as f:
    f.write(json.dumps({"args": args, "stdin": body}) + "\n")
joined = " ".join(args)
m = re.search(r"/issues/(41|42|43)(?:/|$)", joined)
n = int(m.group(1)) if m else 0
issue = {"number": n, "html_url": f"https://github.com/acme/loom/issues/{n}",
         "url": f"https://api.github.com/repos/acme/loom/issues/{n}", "state": "open",
         "title": f"received framework gap {n}", "labels": [{"name": "loom:snag"}],
         "body": "<!-- loom-snag:v1\n{\"source_key\":\"%08x-0000-4000-8000-0000000000%02d\"}\n-->" % (n, n)}
if m and joined.endswith(f"/issues/{n}/comments") and not ("POST" in args or "-X" in args):
    print(json.dumps([]))
elif m and f"/issues/{n}" in joined and not ("POST" in args or "PATCH" in args):
    print(json.dumps(issue))
elif "POST" in args or "PATCH" in args or args[:2] in (["issue", "comment"], ["issue", "close"]):
    print(json.dumps({"ok": True}))
else:
    print(json.dumps([]))
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_LOG": str(log)}


def received(number):
    url = f"https://github.com/acme/loom/issues/{number}"
    snag = loom("new", "snag", f"received framework gap {number}",
                "--set", "direction=received", "--set", f"issue_url={url}").split()[0]
    for section, text in {
        "doing": "Working from a received upstream issue.", "need": "The gap fixed.",
        "gap": "The engine lacks the behavior.", "tried": "Received through setup.",
        "proposal": "Land a requirement and publish its release.", "accept": "The downstream project verifies the released fix.",
    }.items():
        loom("write", snag, section, input=text)
    return snag, url


def land(title, snags, filename):
    args = ["new", "requirement", title, "--from"] + [snag for snag, _ in snags]
    req = loom(*args).split()[0]
    for snag, _ in snags:
        contains(loom("show", snag), "status: tracking")
    order = json.loads(loom("order", req, "--as", "developer"))
    token = order["token"]
    wt = Path(order["workspace"])
    loom("write", req, "design", input="Fix every received snag named by this requirement.", env={"LOOM_ORDER": token})
    loom("write", req, "scenarios", input="- scenarios/todo/received-gap.py", env={"LOOM_ORDER": token})
    loom("write", req, "trace", input="Greenfield: touches no existing files.\n", env={"LOOM_ORDER": token})
    loom("set", req, "traced=yes", env={"LOOM_ORDER": token})
    loom("set", req, "design_by=quantuzo", "scenarios_by=quantuzo", "status=building",
         env={"LOOM_ORDER": token, "LOOM_GATE_BY": "quantuzo"})
    write(wt / filename, "fixed\n")
    git("add", filename, cwd=wt, env={"LOOM_ORDER": token})
    git("commit", "-qm", title, cwd=wt, env={"LOOM_ORDER": token})
    loom("set", req, "status=done", cwd=wt, env={"LOOM_ORDER": token})
    return git("rev-parse", "main").strip()


first = [received(41), received(42)]
third = [received(43)]
two_issue_commit = land("fix two received gaps together", first, "two-gaps.txt")
message = git("show", "-s", "--format=%B", two_issue_commit)
for _, url in first:
    assert message.count(f"Loom-Fixes-Snag: {url}") == 1, message

one_issue_commit = land("fix another received gap", third, "third-gap.txt")
contains(git("show", "-s", "--format=%B", one_issue_commit),
         "Loom-Fixes-Snag: https://github.com/acme/loom/issues/43")
assert not log.exists(), "landing must not close issues before a version exists"

# One release contains both landing commits and publishes one outcome per issue URL.
loom("release", "v9.0.0", env=env)
calls = log.read_text()
assert calls.count("loom-snag-outcome:v1") == 3, calls
for (snag_id, _), number in zip(first + third, (41, 42, 43)):
    contains(calls, f"/issues/{number}")
    contains(loom("show", snag_id), "status: fixed")
contains(calls, "v9.0.0")
contains(calls, two_issue_commit)
contains(calls, one_issue_commit)
