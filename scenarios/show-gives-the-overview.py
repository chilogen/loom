# Scenario: ./loom show <ID> alone gives the overview: the front matter, every part that can be named with the document holding it and whether it holds anything, and the chains, and none of the sections' text
# Checks: REQ-39 Design 1 "The overview is what the deliverable is and where it stands, never what it says"
from lib import *
import re

loom("new", "requirement", "readable page")
loom("new", "requirement", "bigger text", "--from", "REQ-1")
loom("write", "REQ-1", "design", input="Every judgment card is self-contained.\n")
loom("add", "REQ-1", "question", "text=does it open offline?")
loom("add", "REQ-1", "thought", "text=tried a modal first", "by=developer")

out = loom("show", "REQ-1")
for field in ("id: REQ-1", "title: readable page", "status: wanted"):
    contains(out, field)


def part(name):
    m = re.search(rf"^\s*{name}\s.*$", out, re.M)
    if not m:
        fail(f"the overview doesn't list the part {name!r}:\n{out}")
    return m.group(0)


for name in ("want", "said", "questions", "design", "scenarios"):
    contains(part(name), "ledger")
for name in ("thoughts", "changes", "results", "left"):
    contains(part(name), "refs/loom/work/REQ-1")
contains(part("said"), "empty")
contains(part("questions"), "1 entry")
contains(part("thoughts"), "1 entry")
absent(part("design"), "empty")
contains(out, "REQ-2")  # chains: derived from it

for text in ("Every judgment card is self-contained", "does it open offline", "tried a modal first",
             "The principles that decide the essence"):
    absent(out, text)
