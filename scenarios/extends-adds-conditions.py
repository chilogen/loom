# Scenario: any practice can add entry conditions to a kind another module declares: a project extension requiring a field before a requirement enters building makes dev refuse without it, and accept with it
# Checks: REQ-25 Design "A practice adds to another module's kind with [[extends]]" (only adding; behaves as if declared that way)
from lib import *

p = EXAMPLE / "project/extensions/sound"
p.mkdir(parents=True)
write(
    p / "module.toml",
    'name = "sound"\nversion = "0.1.0"\nsummary = "sound review"\n\n[[extends]]\nkind = "requirement"\nrequired = { building = ["sound_by"] }\n',
)
human = {"LOOM_GATE_BY": "amy"}
ex("write", "REQ-2", "trace", input="Greenfield: touches no existing files.\n")
ex("set", "REQ-2", "traced=yes")
contains(refused(ex, "set", "REQ-2", "design_by=amy", "scenarios_by=amy", "status=building", env=human),
         "sound_by")
ex("set", "REQ-2", "design_by=amy", "scenarios_by=amy", "status=building", "sound_by=amy", env=human)
contains(ex("show", "REQ-2"), "status: building")
