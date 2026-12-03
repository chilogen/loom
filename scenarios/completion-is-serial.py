# Scenario: two requirements submitted for completion at once queue: the second waits before its acceptance starts, and once the first has landed it is told to enter again before anything of it is checked; while one is being accepted others still post and take orders; a failed acceptance, or work that changed while being accepted, doesn't finish; a fresh acceptance lands each requirement once
# Checks: REQ-5 Design "completion holds one lock through acceptance and landing"
from lib import *
import subprocess
import time

fw = framework().resolve()
side = Path(str(fw) + "_worktree")
gate = Path(str(GAME) + ".acceptance").resolve()
gate.mkdir()
log, release, failing = gate / "log", gate / "release", gate / "fail"
log.write_text("")

# The acceptance command is a fixture: it says whose work it runs on, waits to be released, and fails on request.
write(
    "accept.py",
    "import pathlib, subprocess, sys, time\n"
    f"gate = pathlib.Path({str(gate)!r})\n"
    "who = subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True).stdout.strip()\n"
    "with open(gate / 'log', 'a') as f:\n    f.write('start ' + who + '\\n')\n"
    "end = time.time() + 120\n"
    "while not (gate / 'release').exists():\n"
    "    if time.time() > end:\n        sys.exit('acceptance was never released')\n"
    "    time.sleep(0.05)\n"
    "if (gate / 'fail').exists():\n    sys.exit('a scenario failed')\n",
)
git("add", "accept.py")
git("commit", "-qm", "acceptance fixture")
verify("python3 accept.py")


def ready(id, title, name):
    loom("new", "requirement", title)
    loom("write", id, "design", input="a design")
    loom("write", id, "scenarios", input="- scenarios/todo/x.py")
    loom("write", id, "trace", input="Greenfield: touches no existing files.\n")
    loom("set", id, "traced=yes")
    loom("set", id, "design_by=quantuzo", "scenarios_by=quantuzo", "status=building", env={"LOOM_GATE_BY": "quantuzo"})
    wt = Path(json.loads(loom("order", id, "--as", "developer"))["workspace"])
    write(wt / name, name + "\n")
    git("add", name, cwd=wt)
    git("commit", "-qm", f"{title} work", cwd=wt)
    return wt


def start(wt, *args):
    out = open(gate / f"out-{time.time_ns()}", "w+")
    return subprocess.Popen([str(wt / "loom"), *args], cwd=wt, stdout=out, stderr=subprocess.STDOUT, text=True), out


def said(out):
    out.flush()
    return Path(out.name).read_text()


def until(what, check):
    end = time.time() + 120
    while not check():
        if time.time() > end:
            fail(f"never happened: {what}")
        time.sleep(0.05)


def finish(p, out):
    code = p.wait(timeout=180)
    return code, said(out)


def landed(id):
    return [s for s in git("log", "--format=%s", "main").splitlines() if s.startswith(f"[{id}]")]


one = ready("REQ-1", "readable page", "one.txt")
two = ready("REQ-2", "lock by tag", "two.txt")
loom("new", "requirement", "a third thing")

# The first is being accepted; the second waits before its own acceptance starts.
a, a_out = start(one, "set", "REQ-1", "status=done")
until("the first acceptance starts", lambda: "start REQ-1-readable-page" in log.read_text())
b, b_out = start(two, "set", "REQ-2", "status=done")
until("the second says it is waiting", lambda: "waiting" in said(b_out))

# Meanwhile others post progress and take orders.
p, p_out = start(two, "add", "REQ-2", "said", "text=still writing while the other is accepted")
assert finish(p, p_out)[0] == 0, said(p_out)
p, p_out = start(fw, "order", "REQ-3", "--as", "developer")
assert finish(p, p_out)[0] == 0, said(p_out)
contains(loom("show", "REQ-3"), "owner: developer")
contains(loom("show", "REQ-2", "said"), "still writing while the other is accepted")
absent(log.read_text(), "REQ-2")
assert a.poll() is None and b.poll() is None
assert not landed("REQ-1")

# The first lands; the second, now behind main, is sent to enter before any check of its work.
release.touch()
code, out = finish(a, a_out)
assert code == 0, out
assert len(landed("REQ-1")) == 1
contains(loom("show", "REQ-1"), "status: done")
code, out = finish(b, b_out)
assert code != 0, out
contains(out, "loom enter REQ-2")
absent(log.read_text(), "REQ-2")
contains(loom("show", "REQ-2"), "status: building")
assert not landed("REQ-2")
loom("enter", "REQ-2")
git("merge-base", "--is-ancestor", "main", "HEAD", cwd=two)

# A failed acceptance doesn't finish.
failing.touch()
contains(refused(loom, "set", "REQ-2", "status=done", cwd=two), "a scenario failed")
contains(loom("show", "REQ-2"), "status: building")
assert not landed("REQ-2")
failing.unlink()

# Work that changed while it was being accepted doesn't finish either.
release.unlink()
seen = log.read_text().count("start REQ-2-lock-by-tag")
b, b_out = start(two, "set", "REQ-2", "status=done")
until("the acceptance starts", lambda: log.read_text().count("start REQ-2-lock-by-tag") > seen)
write(two / "two.txt", "changed late\n")
git("commit", "-qam", "a late change", cwd=two)
release.touch()
code, out = finish(b, b_out)
assert code != 0, out
contains(out, "changed")
contains(loom("show", "REQ-2"), "status: building")
assert not landed("REQ-2")

# A fresh acceptance of what is there now lands it, once.
loom("set", "REQ-2", "status=done", cwd=two)
assert len(landed("REQ-1")) == 1 and len(landed("REQ-2")) == 1
assert git("show", "main:two.txt") == "changed late\n"
git("cat-file", "-e", "main:one.txt")
for id in ("REQ-1", "REQ-2"):
    out = loom("show", id)
    contains(out, "status: done")
    contains(out, "merged:")
