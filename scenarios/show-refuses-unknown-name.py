# Scenario: naming a part the deliverable doesn't have, among parts it does, refuses the whole call: none of the parts is printed, and the refusal names what wasn't found and lists what can be named
# Checks: REQ-39 Design 2 "Any unknown name refuses the whole call before printing anything, listing what can be named"
from lib import *

loom("new", "requirement", "readable page")
loom("write", "REQ-1", "design", input="Every judgment card is self-contained.\n")
loom("add", "REQ-1", "question", "text=does it open offline?")
loom("add", "REQ-1", "thought", "text=tried a modal first", "by=developer")

for unknown in ("nothing-here", "Q-9"):
    out = refused(loom, "show", "REQ-1", "design", unknown, "thoughts")
    contains(out, unknown)
    for name in ("want", "said", "questions", "design", "scenarios", "thoughts", "changes", "results", "left"):
        contains(out, name)
    for text in ("Every judgment card is self-contained", "tried a modal first", "does it open offline"):
        absent(out, text)
