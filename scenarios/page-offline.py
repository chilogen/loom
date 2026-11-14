# Scenario: ./loom open serves the page and every file it references from the engine itself; nothing is loaded from the network
# Checks: REQ-2 design "Static front end"
# Approved: quantuzo
from lib import *
import re

port = ex("open", "--no-browser", "--port", "0", "--print-port").strip()
atexit.register(lambda: ex("open", "--stop"))


def get(path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/" + path.lstrip("/")) as r:
        return r.read().decode()


page = get("")
assert re.search("<html|<!doctype", page, re.I)
refs = re.findall(r'(?:src|href)="([^"#]+)"', page)
assert refs
for ref in refs:
    assert not ref.startswith(("http:", "https:", "//"))
    body = get(ref)
    assert not re.search(
        r"(src=|href=|url\(|import[^;]*from|import\(|fetch\()\s*[\"']?(https?:)?//",
        body,
    )
