# Scenario: taking an order prepares the requirement's own worktree beside the main checkout and returns its path and branch, leaving the caller's branch and unfinished files alone; a branch already checked out somewhere is reused where it is, also on takeover; when the place is occupied or preparation fails, the files are kept and nothing is claimed; orders taken at the same moment each get their own workspace, one order per requirement, and each posts from its own
# Checks: REQ-5 Design "order prepares and returns a workspace"
from lib import *
import subprocess

fw = framework().resolve()
side = Path(str(fw) + "_worktree")

# A project capability prepares every workspace: it leaves a mark there, and can't prepare REQ-5.
m = Path("project/extensions/prep")
m.mkdir(parents=True)
write(
    m / "module.toml",
    'name = "prep"\nversion = "0.0.1"\nsummary = "prepares a workspace"\n\n[[hooks]]\non = "workspace:ready"\n'
    'run = "test \\"$LOOM_ID\\" != REQ-5 || { echo assets unavailable; exit 1; }; echo ready > .prepared"\n'
    'description = "assets are in place"\n',
)
loom("sync")
with open(".gitignore", "a") as f:
    f.write(".prepared\n")
git("add", "-A")
git("commit", "-qm", "workspace preparation")
titles = ["readable page", "lock by tag", "older work", "occupied place", "no assets", "left lane", "right lane", "wanted twice"]
for title in titles:
    loom("new", "requirement", title)


def start(*args, cwd=fw, env=None):
    return subprocess.Popen(
        [str(Path(cwd) / "loom"), *args], cwd=cwd, env=dict(os.environ, **(env or {})),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )


def finish(p):
    out, err = p.communicate(timeout=120)
    return p.returncode, out, err


def unowned(id):
    import re

    assert not re.search(r"^owner: *[^ \n]", loom("show", id), re.M), id


# The caller has unfinished work of its own: a new file and an edit.
write("draft.txt", "half an idea\n")
with open("README.md", "a") as f:
    f.write("an unfinished sentence\n")
before = git("status", "--porcelain")
order = json.loads(loom("order", "REQ-1", "--as", "developer"))
one = side / "REQ-1"
assert order["workspace"] == str(one), order["workspace"]
assert order["branch"] == "REQ-1-readable-page"
assert order["token"] and order["role"] and order["context"]
assert git("branch", "--show-current", cwd=one).strip() == "REQ-1-readable-page"
assert git("rev-parse", "HEAD", cwd=one) == git("rev-parse", "main")
assert (one / ".prepared").is_file() and not Path(".prepared").exists()
assert git("branch", "--show-current").strip() == "main"
assert git("status", "--porcelain") == before
assert Path("draft.txt").read_text() == "half an idea\n"
assert not (one / "draft.txt").exists()
absent((one / "README.md").read_text(), "an unfinished sentence")
contains(loom("show", "REQ-1"), "owner: developer")

# It continues there: loom commands run in the workspace, and what it writes stays there.
e = {"LOOM_ORDER": order["token"]}
loom("add", "REQ-1", "thought", "text=render with marked", env=e, cwd=one)
write(one / "page.txt", "work in one\n")
assert git("status", "--porcelain", cwd=one).strip()
assert git("status", "--porcelain") == before

# Taken again, and taken over: the same workspace, not a second one.
contains(loom("enter", "REQ-1"), str(one))
contains(refused(loom, "order", "REQ-1", "--as", "developer"), "already been taken")
again = json.loads(loom("order", "REQ-1", "--as", "developer", "--takeover", env={"LOOM_STALE_AFTER_HOURS": "0"}))
assert again["workspace"] == str(one) and again["token"] != order["token"]
contains(refused(loom, "add", "REQ-1", "said", "text=late", env=e, cwd=one), "taken over")
contains(loom("show", "REQ-1", "thoughts"), "render with marked")

# From another requirement's workspace the place is still beside the main checkout.
two = json.loads(loom("order", "REQ-6", "--as", "developer", cwd=one))
assert two["workspace"] == str(side / "REQ-6"), two["workspace"]

# A worktree the harness made for the branch is reused where it is.
own = Path(str(GAME) + ".harness-made").resolve()
git("worktree", "add", "-q", "-b", "REQ-2-lock-by-tag", str(own), "main")
assert json.loads(loom("order", "REQ-2", "--as", "developer"))["workspace"] == str(own)
assert not (side / "REQ-2").exists()

# Older work in the original checkout stays where it is.
git("stash", "-q", "--include-untracked")
git("switch", "-q", "-c", "REQ-3-older-work")
assert Path(json.loads(loom("order", "REQ-3", "--as", "developer"))["workspace"]).resolve() == fw.resolve()
assert not (side / "REQ-3").exists()
git("switch", "-q", "main")
git("stash", "pop", "-q")

# The place is occupied by something else: nothing touched, nothing claimed.
(side / "REQ-4").mkdir()
write(side / "REQ-4/notes.txt", "someone's notes\n")
contains(refused(loom, "order", "REQ-4", "--as", "developer"), str(side / "REQ-4"))
assert (side / "REQ-4/notes.txt").read_text() == "someone's notes\n"
unowned("REQ-4")
assert not git("branch", "--list", "REQ-4-*").strip()

# Preparation fails: the workspace is kept and named, nothing claimed.
out = refused(loom, "order", "REQ-5", "--as", "developer")
contains(out, "assets unavailable")
contains(out, str(side / "REQ-5"))
assert (side / "REQ-5/loom").is_file()
unowned("REQ-5")

# Two requirements at the same moment: each gets its own; one requirement wanted twice: one order.
unowned("REQ-7")
lanes = [start("order", "REQ-7", "--as", "developer"), start("order", "REQ-8", "--as", "developer"),
         start("order", "REQ-8", "--as", "developer")]
results = [finish(p) for p in lanes]
assert results[0][0] == 0, results[0]
assert json.loads(results[0][1])["workspace"] == str(side / "REQ-7")
twice = results[1:]
assert sorted(r[0] != 0 for r in twice) == [False, True], twice
won = next(r for r in twice if r[0] == 0)
assert json.loads(won[1])["workspace"] == str(side / "REQ-8")
contains(loom("show", "REQ-8"), "owner: developer")

# Both post at the same moment, each from its own workspace.
posts = [start("add", "REQ-6", "said", "text=left lane speaks", cwd=side / "REQ-6"),
         start("add", "REQ-7", "said", "text=right lane speaks", cwd=side / "REQ-7")]
for r in [finish(p) for p in posts]:
    assert r[0] == 0, r
contains(loom("show", "REQ-6", "said"), "left lane speaks")
contains(loom("show", "REQ-7", "said"), "right lane speaks")
assert git("branch", "--show-current").strip() == "main"
assert git("status", "--porcelain") == before
