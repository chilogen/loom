# Scenario: naming sections of the ledger document and the work record and an entry id in one call prints them in the order named, each once; the output is split by the stored anchored headings (an entry under its section's heading) and each section's content is verbatim, a plain ## heading inside it included
# Checks: REQ-39 Design 2 "Sections are named the way write names them" and Design 3 "The anchor that delimits a section in storage delimits it in output"
from lib import *
import re

ANCHORED = re.compile(r"^## .*<!-- @([\w-]+) -->\s*$")

loom("new", "requirement", "readable page")
loom("write", "REQ-1", "want", input="Judgment cards read on their own.\n")
loom("write", "REQ-1", "design",
     input="Every judgment card is self-contained.\n\n## Notes from the playtest\n- the parry window felt short\n")
loom("add", "REQ-1", "question", "text=does it open offline?")
loom("add", "REQ-1", "question", "text=does it fit a phone?")
loom("add", "REQ-1", "thought", "text=tried a modal first", "by=developer")


def parts(text):
    """[(anchor, content)] split at anchored headings; content as printed after the heading."""
    out, anchor, body = [], None, []
    for line in text.splitlines():
        m = ANCHORED.match(line)
        if m:
            if anchor:
                out.append((anchor, "\n".join(body).rstrip("\n")))
            anchor, body = m.group(1), []
        elif anchor:
            body.append(line)
        elif line.strip():
            fail(f"text before the first anchored heading: {line!r}\n{text}")
    if anchor:
        out.append((anchor, "\n".join(body).rstrip("\n")))
    return out


def stored(path, anchor):
    """The section as the file stores it: the lines after its anchored heading, up to the next one."""
    lines = Path(path).read_text().splitlines()
    i = next(i for i, l in enumerate(lines) if (m := ANCHORED.match(l)) and m.group(1) == anchor)
    j = next((j for j in range(i + 1, len(lines)) if ANCHORED.match(lines[j])), len(lines))
    return "\n".join(lines[i + 1:j]).rstrip("\n")


ledger = next(Path(".ledger").rglob("*REQ-1-*.md"))
work = Path(str(Path.cwd().resolve()) + "_worktree") / "REQ-1/records/REQ-1.md"

shown = parts(loom("show", "REQ-1", "thoughts", "design", "Q-2", "want"))
assert [a for a, _ in shown] == ["thoughts", "design", "questions", "want"], shown
got = dict(shown)
assert got["thoughts"] == stored(work, "thoughts"), got["thoughts"]
assert got["design"] == stored(ledger, "design"), got["design"]
assert got["want"] == stored(ledger, "want"), got["want"]
contains(got["design"], "## Notes from the playtest")
contains(got["design"], "- the parry window felt short")
assert got["questions"].strip().splitlines() == [l for l in stored(ledger, "questions").splitlines() if "Q-2" in l], got["questions"]

# A section named together with one of its entries, or twice, prints once and whole.
shown = parts(loom("show", "REQ-1", "questions", "Q-1", "questions"))
assert [a for a, _ in shown] == ["questions"], shown
assert shown[0][1] == stored(ledger, "questions"), shown
