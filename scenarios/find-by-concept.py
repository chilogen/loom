# Scenario: a deliverable states which concepts it's about; asking ./loom by concept finds the related ones; when creating, existing ones with the same concept are listed on the spot
# Checks: design/project.md "Rules that hold on both sides exist only once" (find by concept)
# Approved:
from lib import *
import re

loom("new", "requirement", "parry", "--set", "about=parry,feel")
loom("new", "requirement", "dash", "--set", "about=feel")
loom("new", "requirement", "save")
out = loom("about", "feel")
contains(out, "REQ-1")
contains(out, "REQ-2")
absent(out, "REQ-3")
absent(loom("about", "parry"), "REQ-2")
absent(loom("about", "online"), "REQ")
out = loom("about")
assert re.search("feel.*2", out) and re.search("parry.*1", out)
contains(loom("new", "requirement", "parry retune", "--set", "about=parry"), "REQ-1")
loom("set", "REQ-3", "about=save")
contains(loom("about", "save"), "REQ-3")
