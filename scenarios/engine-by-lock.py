# Scenario: a new project has no copy of the engine, only a one-line lock naming a specific upstream version and its commit; each machine fetches by the lock once and can refetch if lost; another checkout uses the same version; a new upstream version doesn't change it, and upgrading is a one-line change to the lock; if upstream moves the version to another commit, fetching reports an error
# Checks: design/project.md "The engine doesn't live in the project; the project only records which version it uses", design/two-histories.md "Versions are tags, the lock doesn't write itself"
# Approved: quantuzo
from lib import *

t = Path(str(GAME) + ".lock")
t.mkdir()
src = t / "upstream"
copy_source(LOOM, src)
(src / "VERSION").unlink(missing_ok=True)
git("-C", src, "init", "-q", "-b", "main")
git("-C", src, "add", "-A")
git("-C", src, "commit", "-q", "-m", "upstream")
git("-C", src, "tag", "-a", "v0.1.0", "-m", "first version")
c1 = git("-C", src, "rev-parse", "HEAD").strip()
os.environ["XDG_CACHE_HOME"] = str(t / "machine1")
command([sys.executable, src / "loom.py", "init", t / "proj"])
os.chdir(t / "proj")
assert not Path(".loom").exists()
import re

assert not re.search(r"(^|/)loomkit/|(^|/)loom\.py$", git("ls-files"), re.M)
assert len(Path("loom.lock").read_text().splitlines()) == 1
for text in (str(src), "v0.1.0", c1):
    contains(Path("loom.lock").read_text(), text)
contains(loom("version"), "0.1.0")
loom("check")
contains(loom("version"), c1)
git("clone", "-q", str(t / "proj"), str(t / "proj2"))
os.chdir(t / "proj2")
os.environ["XDG_CACHE_HOME"] = str(t / "machine2")
contains(loom("version"), c1)
assert len(list((t / "machine2/loom").iterdir())) == 1
shutil.rmtree(t / "machine2")
contains(loom("version"), c1)
with (src / "loomkit/__init__.py").open("a") as f:
    f.write("# a new version\n")
git("-C", src, "commit", "-q", "-am", "new version")
git("-C", src, "tag", "-a", "v0.2.0", "-m", "new version")
c2 = git("-C", src, "rev-parse", "HEAD").strip()
os.chdir(t / "proj")
os.environ["XDG_CACHE_HOME"] = str(t / "machine1")
absent(loom("version"), "0.2.0")
loom("upgrade")
for text in ("v0.2.0", c2):
    contains(Path("loom.lock").read_text(), text)
assert len(Path("loom.lock").read_text().splitlines()) == 1
assert git("diff", "--numstat", "--", "loom.lock").split()[:2] == ["1", "1"]
contains(loom("version"), "0.2.0")
absent(
    loom("version", cwd=t / "proj2", env={"XDG_CACHE_HOME": str(t / "machine2")}),
    "0.2.0",
)
git("-C", src, "tag", "-f", "-a", "v0.2.0", "-m", "moved", c1)
contains(
    refused(loom, "version", env={"XDG_CACHE_HOME": str(t / "machine4")}), "v0.2.0"
)
git("-C", src, "tag", "-f", "-a", "v0.2.0", "-m", "moved back", c2)
src.rename(str(src) + ".gone")
loom("check")
contains(
    refused(loom, "version", env={"XDG_CACHE_HOME": str(t / "machine3")}), str(src)
)
