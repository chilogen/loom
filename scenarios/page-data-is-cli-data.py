# Scenario: what the page server returns is what the commands show, for any practice: cards = next human --json, a deliverable = export <ID>, the board lists the same deliverables and statuses as ./loom board; an unknown ID gets 404 with a reason
# Checks: REQ-2 design "One source for data", "Server"
# Approved:
from lib import *
import re
from urllib.error import HTTPError

# The example's REQ-2 waits on a human: its design and scenarios are written, neither judged.
port = ex("open", "--no-browser", "--port", "0", "--print-port").strip()
atexit.register(lambda: ex("open", "--stop"))


def get(path):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}") as r:
            return r.status, json.loads(r.read())
    except HTTPError as e:
        return e.code, json.loads(e.read())


for path, args in (
    ("/judgments", ("next", "human", "--json")),
    ("/doc/REQ-2", ("export", "REQ-2")),
    ("/schema", ("export", "--schema")),
):
    code, body = get(path)
    assert code == 200
    assert body == json.loads(ex(*args))
code, board = get("/board")
assert code == 200
cli = ex("board")


def walk(v, id, status):
    if isinstance(v, dict):
        return (v.get("id") == id and v.get("status") == status) or any(
            walk(x, id, status) for x in v.values()
        )
    return isinstance(v, list) and any(walk(x, id, status) for x in v)


for id, status in re.findall(r"^\| ([A-Z]+-[0-9]+) \| ([a-z-]+) ", cli, re.M):
    assert walk(board, id, status)
code, body = get("/doc/NOPE-999")
assert code == 404
assert body["error"]
contains(cli, "# Board")
contains(cli, "| ID | Status | Title | Owner |")
