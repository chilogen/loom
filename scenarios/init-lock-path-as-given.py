# Scenario: loom init run through a symlinked path records the engine source in the lock as the path it was invoked through, not the symlink-resolved one, and the new project fetches its engine through that path
# Checks: FIX-16; REQ-20 (the lock names the upstream the project was created from, as given)
# Approved: quantuzo
from lib import *

t = Path(str(GAME) + ".linked")
real = t / "real"
real.mkdir(parents=True)
copy_source(LOOM, real / "upstream")
git("-C", real / "upstream", "init", "-q", "-b", "main")
git("-C", real / "upstream", "add", "-A")
git("-C", real / "upstream", "commit", "-q", "-m", "upstream")
link = t / "link"
link.symlink_to(real, target_is_directory=True)
src = link / "upstream"
os.environ["XDG_CACHE_HOME"] = str(t / "machine")
command([sys.executable, src / "loom.py", "init", t / "proj"])
os.chdir(t / "proj")
recorded = Path("loom.lock").read_text().split()[0]
assert recorded == str(src), f"lock records {recorded!r}, expected the path as invoked {str(src)!r}"
contains(loom("version"), str(src))
