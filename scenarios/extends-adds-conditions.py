# Scenario: any practice can add entry conditions to a kind another module declares: a project extension requiring a field before a thread enters review makes the game practice refuse without it, and accept with it
# Checks: REQ-25 Design "A practice adds to another module's kind with [[extends]]" (only adding; behaves as if declared that way)
# Approved: quantuzo
from lib import *

p = EXAMPLE / "project/extensions/sound"
p.mkdir(parents=True)
write(
    p / "module.toml",
    'name = "sound"\nversion = "0.1.0"\nsummary = "sound review"\n\n[[extends]]\nkind = "thread"\nrequired = { review = ["sound_by"] }\n',
)
ex("add", "THREAD-2", "fr", "text=flash cue 0.2 s before the parry")
ex("add", "THREAD-2", "ac", "text=flash appears 0.2 s before the judgment window")
contains(refused(ex, "set", "THREAD-2", "status=review"), "sound_by")
ex("set", "THREAD-2", "status=review", "sound_by=amy")
contains(ex("show", "THREAD-2"), "status: review")
