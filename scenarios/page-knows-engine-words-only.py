# Scenario: the page's own files name no kind, prefix or gate of any practice; what a practice calls things reaches the page only as data
# Checks: REQ-2 design "The page knows engine words only"
# Approved: quantuzo
from lib import *
import re

port = ex("open", "--no-browser", "--port", "0", "--print-port").strip()
atexit.register(lambda: ex("open", "--stop"))
words = {"REQ", "requirement"}
for schema in (
    json.loads(ex("export", "--schema")),
    json.loads(
        command(
            [sys.executable, LOOM / "loom.py", "--root", GAME, "export", "--schema"]
        )
    ),
):
    for name, kind in schema["kinds"].items():
        words |= {name, kind["prefix"]} | {g["name"] for g in kind["gates"]}
assert words


def get(path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/" + path.lstrip("/")) as r:
        return r.read().decode()


page = get("")
refs = re.findall(r'(?:src|href)="([^"#]+)"', page)
all = page + "\n" + "\n".join(get(f) for f in refs)
for word in words:
    assert not re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", all), word
