# Scenario: finished deliverables sink in the folder by their kind's terminal statuses, not by two literal words: the first terminal status is tier 5, the others tier 6, and check flags a wrong number
# Checks: FIX-4 Guard; design/two-histories.md "What follows" (sorting is decided by the number at the front of the file name)
# Approved:
from lib import *

# A practice whose finished statuses are neither "done" nor "dropped": printed (first terminal) and spiked.
m = Path("project/extensions/desk")
(m / "templates").mkdir(parents=True)
write(
    m / "module.toml",
    'name = "desk"\nversion = "0.0.1"\nsummary = "manuscripts go to press or get spiked"\n\n[who]\ndesk = "editorial desk"\n\n'
    '[[kinds]]\nname = "piece"\nprefix = "PIECE"\ndir = "desk/pieces"\ntemplate = "templates/piece.md"\nloop = "desk"\n'
    'statuses = ["draft", "printed", "spiked"]\nterminal = ["printed", "spiked"]\n',
)
write(
    m / "templates/piece.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: draft\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n",
)
loom("sync")
folder = Path(".ledger/desk/pieces")
loom("new", "piece", "front page")
loom("new", "piece", "rumour")


def names():
    return sorted(p.name for p in folder.iterdir())


loom("set", "PIECE-1", "status=printed")
if not any(n.startswith("5-PIECE-1") for n in names()):
    fail(f"a printed piece (the kind's first terminal status) isn't tier 5: {names()}")
loom("set", "PIECE-2", "status=spiked")
if not any(n.startswith("6-PIECE-2") for n in names()):
    fail(f"a spiked piece (a later terminal status) isn't tier 6: {names()}")
loom("check")
