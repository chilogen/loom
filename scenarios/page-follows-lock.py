# Scenario: once the lock moves to another engine version, a page started earlier stops serving the old engine: reading it says Loom changed and to run ./loom open again, and a judgment clicked on it is refused and not posted
# Checks: design/project.md "The engine doesn't live in the project": ./loom always runs the version the lock points to (confirmed with REQ-1); guards FIX-3

from lib import *
import urllib.error

framework()


def land(title, change):
    """A requirement from wanted to one commit on main, through its own workspace."""
    id = loom("new", "requirement", title).split()[0]
    wt = Path(json.loads(loom("order", id, "--as", "developer"))["workspace"])
    loom("write", id, "design", input=f"{title}.")
    loom("write", id, "scenarios", input="- scenarios/todo/x.py")
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n")
    loom("set", id, "traced=yes")
    loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", "status=building",
         env={"LOOM_GATE_BY": "quantuzo"})
    change(wt)
    git("add", "-A", cwd=wt)
    git("commit", "-qm", title, cwd=wt)
    loom("set", id, "status=done", cwd=wt)
    return id


def append(path, text):
    def change(wt):
        p = Path(wt) / path
        p.write_text(p.read_text() + text)
    return change

verify("true")
loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Cards are self-contained.\n")
port = loom("open", "--no-browser", "--port", "0", "--print-port").strip()
atexit.register(lambda: loom("open", "--stop"))


def http(method, path, body=None):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        json.dumps(body).encode() if body is not None else None,
        {"Content-Type": "application/json"},
        method=method,
    )
    try:
        response = urllib.request.urlopen(req)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.code, response.read().decode()


assert http("GET", "/judgments")[0] == 200

# A new engine version is cut, and the lock (latest) now points to it.
land("change engine", append("loomkit/__init__.py", "\n# a new version\n"))
loom("upgrade")

status, out = http("GET", "/judgments")
assert status != 200, "after the lock moved, the page still serves data from the old engine"
contains(out, "loom open")
status, out = http("POST", "/judge", {"id": "REQ-1", "set": {"design_by": "quantuzo"}})
assert status != 200, "after the lock moved, a judgment was posted through the old engine"
contains(out, "loom open")
assert any(line.startswith("design_by:") and not line.split(":", 1)[1].strip()
           for line in loom("show", "REQ-1").splitlines()), "the refused judgment was posted anyway"
