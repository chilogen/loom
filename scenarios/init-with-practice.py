# Scenario: whichever practice is chosen when creating a project, the scaffold and AGENTS.md come from that practice; not choosing gives the game-making practice (dev and game-dev), choosing another gives none of the game stuff
# Checks: design/project.md "core is the ledger's module; the practice is a module the project enables"
# Approved:
from lib import *
import re

assert re.search(r'^modules = \[.*"dev".*"game-dev"', Path("loom.toml").read_text(), re.M)
assert Path("game").is_dir() and Path("project/vision.md").is_file()
contains(Path("AGENTS.md").read_text(), "requirement")
contains(loom("new", "requirement", "parry"), "REQ-1")
p = Path(str(GAME) + ".practice/desk")
(p / "templates").mkdir(parents=True)
(p / "scaffold/desk").mkdir(parents=True)
write(
    p / "module.toml",
    'name = "desk"\nversion = "0.0.1"\nsummary = "manuscripts go through editing and press"\n\n[who]\ndesk = "editorial desk"\n\n[[kinds]]\nname = "piece"\nprefix = "PIECE"\ndir = "desk/pieces"\ntemplate = "templates/piece.md"\nloop = "desk"\nstatuses = ["draft", "printed"]\nterminal = ["printed"]\ndone = "printed"\n',
)

write(
    p / "templates/piece.md",
    "---\nid: {{id}}\ntitle: {{title}}\nstatus: draft\nowner:\nfrom: {{from}}\ncreated: {{date}}\nupdated: {{date}}\n---\n# {{title}}\n",
)
write(
    p / "AGENTS.base.md",
    "This is a newspaper. Manuscripts are written under desk/, and need a signature before going to press.\n",
)
write(p / "scaffold/desk/style.md", "# Style guide\n")
paper = Path(str(GAME) + ".paper")
command([sys.executable, LOOM / "loom.py", "init", paper, "--practice", p])
os.chdir(paper)
assert Path("desk/style.md").is_file()
assert not any(Path(x).exists() for x in ("game", "prototypes", "project/vision.md"))
text = Path("AGENTS.md").read_text()
contains(text, "This is a newspaper")
assert not re.search(r"requirement|\bREQ\b|REQ-|\bprototype\b|\bplaytest", text)
assert Path("project/extensions/desk/module.toml").is_file()
contains(loom("new", "piece", "front page"), "PIECE-1")
refused(loom, "new", "requirement", "parry")
loom("check")
loom("sync", "--check")
