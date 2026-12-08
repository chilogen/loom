# Scenario: ./loom check treats a finished deliverable that has sunk in the folder (5- done, 6- dropped) as an archive and says nothing about it, while a wanted requirement written before the template had Trace still gets the warning, and a new requirement pointing from the archived one checks clean
# Checks: REQ-50 Design 1 "What archived means", 2 "Archived deliverables are skipped in full", 4 "Archived deliverables still exist for others", 5 "Supersedes REQ-49 Design 4"
from lib import *

contains(ex("show", "REQ-1").splitlines()[0], "/5-REQ-1-")
contains(ex("show", "REQ-4").splitlines()[0], "/6-REQ-4-")

out = ex("check", combined=True)
for line in out.splitlines():
    if line.startswith(("WARN", "ERROR")):
        absent(line, "REQ-1-")
        absent(line, "REQ-4-")
contains(out, "./loom write REQ-2 trace adds it")

ex("new", "requirement", "parry sound", "--from", "REQ-1")
absent(ex("check", combined=True), "ERROR")
