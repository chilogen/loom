# Scenario: a practice whose claim says starting is moving on still moves: claiming a chore declared to move from open to doing takes it to doing
# Checks: design/project.md "The framework development practice is the framework repository's own extension" — a kind's claim may leave out the status it moves to
# Approved:
from lib import *

m = Path("project/extensions/chores")
(m / "templates").mkdir(parents=True)
(m / "agents").mkdir()
write(
    m / "module.toml",
    'name = "chores"\nversion = "0.0.1"\nsummary = "chores: taking one is starting it"\n\n[who]\nchores = "chores"\n\n'
    '[[kinds]]\nname = "chore"\nprefix = "CHORE"\ndir = "pipeline/chores"\ntemplate = "templates/chore.md"\nloop = "chores"\n'
    'statuses = ["open", "doing", "done"]\nterminal = ["done"]\nclaim = { from = "open", to = "doing" }\n',
)
write(
    m / "templates/chore.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: open\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n",
)
write(m / "agents/handler.md", "---\nname: loom-handler\ndescription: Does chores\n---\nDo the chore.\n")
loom("sync")
loom("new", "chore", "pack up")
contains(loom("show", "CHORE-1"), "status: open")
loom("order", "CHORE-1", "--as", "handler")
out = loom("show", "CHORE-1")
contains(out, "status: doing")
contains(out, "owner: handler")
