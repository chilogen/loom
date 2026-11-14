# Scenario: a deliverable states which concepts it's about; asking ./loom by concept finds the related ones; when creating, existing ones with the same concept are listed on the spot
# Checks: design/project.md "Rules that hold on both sides exist only once" (find by concept)
# Approved: quantuzo
from lib import *
import re

loom("new", "thread", "parry", "--set", "about=parry,feel")
loom("new", "thread", "dash", "--set", "about=feel")
loom("new", "thread", "save")
out = loom("about", "feel")
contains(out, "THREAD-1")
contains(out, "THREAD-2")
absent(out, "THREAD-3")
absent(loom("about", "parry"), "THREAD-2")
absent(loom("about", "online"), "THREAD")
out = loom("about")
assert re.search("feel.*2", out) and re.search("parry.*1", out)
contains(loom("new", "thread", "parry retune", "--set", "about=parry"), "THREAD-1")
loom("set", "THREAD-3", "about=save")
contains(loom("about", "save"), "THREAD-3")
