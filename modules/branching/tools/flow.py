"""branching module: one branch per thread; state belongs to the ledger; main only takes finished threads.

Branch                      From            Merges into            Merge conditions (checked by ./loom finish)
thread/THREAD-xxxx-*      main              main             the thread is finalized (production), all its tasks passed review and are merged; verify passes
task/TASK-xxxx-*          its thread's branch       its thread's branch       the task passed review (done); fix tasks have exactly one commit per FB
                          (the thread is merged into main, or the task comes only from feedback — fixes, infrastructure: main → main, verify passes)
version                      —                 tag v<version>       the build is triaged, with no critical feedback

There are no branches without a deliverable: infrastructure changes are tasks too (lane=infra, with triaged feedback recorded by ./loom report as the basis).
A branch that changed team-wide conventions (core config conventions) needs human confirmation (convention_by) before merging.
Worktrees live under .worktrees/<ID>/ in the main repository (already ignored by .gitignore), so jitr rules apply in worktrees too.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loom  # noqa: E402
from gitops import *  # noqa: E402,F401,F403
from batch import autosquash, check_fb_commits, check_conventions, cmd_pluck, hook_check  # noqa: E402


# ------------------------------------------------------------------ deliverable ↔ branch
def plan(pl, doc):
    """Returns (branch name, based on, merge target)."""
    stem = doc.path.stem
    if doc.kind == "thread":
        return f"thread/{stem}", MAIN, MAIN
    if doc.kind == "task":
        th = loom.thread_of(pl, doc)
        if th and th.status == "production" and not th.meta.get("merged"):
            tb = th.meta.get("branch") or f"thread/{th.path.stem}"
            return f"task/{stem}", tb, tb
        return f"task/{stem}", MAIN, MAIN
    die(f"{doc.kind} has no corresponding branch (THREAD / TASK supported)")


def ensure_branch(pl, doc) -> str:
    """Create (or reuse) a branch for a deliverable and return the branch name. Does not switch the worktree."""
    if not exists(MAIN):
        die(f"main branch {MAIN} not found (make a commit on {MAIN} first)")
    if doc.kind == "thread" and doc.status in ("done", "parked", "dropped"):
        die(f"{doc.id} is already {doc.status}")
    if doc.kind == "task":
        th = loom.thread_of(pl, doc)
        if th and th.status in ("sketch", "prototype", "review"):
            die(f"{th.id} isn't finalized yet ({th.status}); the task can't start")
        if doc.status not in ("todo", "doing", "blocked"):
            die(f"{doc.id} has status {doc.status}")
    name, base, target = plan(pl, doc)
    fetch()
    for b in {base, MAIN, name}:
        fast_forward(b)
    if base != MAIN:                                   # a task's base is the thread's branch: create it first if missing, and keep it up with main
        th = loom.thread_of(pl, doc)
        ensure_branch(pl, th)
        if behind(base, MAIN):
            print(f"{base} is behind {MAIN}; syncing first:")
            merge(base, MAIN, f"[{th.id}] sync {MAIN}")
    if not exists(name):
        git("branch", name, base)
        push("-u", name)
        print(f"  + {name} (from {base}, merged into {target} when done)")
    if doc.meta.get("branch") != name:
        loom_cli("set", doc.id, f"branch={name}")
        doc.meta["branch"] = name
    return name


def cmd_start(id_, worktree=False, as_=None, takeover=False):
    pl = pipeline()
    doc = pl.get(id_)
    if takeover and not (as_ and doc.kind == "task"):
        die("--takeover is for taking over tasks: ./loom start TASK-x --as <new-name> --worktree --takeover")
    if as_ and doc.kind == "task":
        loom_cli("claim", id_, "--as", as_, *(["--takeover"] if takeover else []))
        pl = pipeline()
        doc = pl.get(id_)
    name = ensure_branch(pl, doc)
    if worktree:
        d = main_top() / WT_DIR / id_
        if name not in worktrees():
            d.parent.mkdir(parents=True, exist_ok=True)
            git("worktree", "add", "-q", str(d), name)
        d = worktrees()[name]
    else:
        git("checkout", "-q", name)
        d = ROOT
    prepare_workspace(d, id_)
    print(f"worktree: {d} (ready, just enter it and work)" if worktree else f"switched to {name} (ready)")
    if takeover:
        handoff(pipeline(), pipeline().get(id_), name, d)


def handoff(pl, doc, name: str, wt: Path):
    """Lay out what the previous holder left when taking over: don't depend on the previous holder remembering to write a handoff."""
    _, base, _ = plan(pl, doc)
    print(f"\n━━ Taking over {doc.id}: what the predecessor left")
    progress = loom.strip_comments(doc.section("@progress")).strip()
    print("Progress log:\n" + ("\n".join("  " + l for l in progress.splitlines()) if progress else "  (none)"))
    log = subprocess.run(["git", "log", "--format=  %h %ar %s", f"{base}..{name}"], cwd=ROOT, capture_output=True,
                         text=True).stdout.rstrip() if exists(base) else ""
    print(f"commits already on the branch ({base}..{name}):\n" + (log or "  (none)"))
    status = subprocess.run(["git", "status", "--short"], cwd=wt, capture_output=True, text=True).stdout.rstrip()
    print("Uncommitted changes in the worktree (the predecessor's half-done work; look before deciding whether to keep it):\n" + ("\n".join("  " + l for l in status.splitlines()) or "  (none)"))


def prepare_workspace(d: Path, id_: str):
    """Deterministic preparation done on every start: each module's workspace:ready hook (such as pulling assets), then the project's prepare command.
    Runs under the worktree's own .loom, and the LOOM_ROOT hooks see is this worktree. Repeating start redoes it, so after a failure, fix it and start again."""
    r = subprocess.run([sys.executable, str(d / ".loom" / "loom.py"), "--root", str(d), "hook", "workspace:ready", "--id", id_],
                       cwd=d)
    if r.returncode != 0:
        die(f"{d} is checked out but not prepared (see the hook output above); fix it and run ./loom start {id_} again")
    if cmd := CFG.get("prepare", "").strip():
        print(f"  ↳ prepare: {cmd}")
        if subprocess.run(cmd, shell=True, cwd=d).returncode != 0:
            die(f"{d}'s prepare command failed: {cmd} (loom.toml [module.branching] prepare); fix it and run ./loom start {id_} again")


def cmd_finish(arg):
    if not re.match(r"^[A-Z]+-\d{4}$", arg):
        die("usage: ./loom finish <THREAD/TASK ID>. There are no branches without a deliverable: infrastructure changes are tasks too (./loom report first)")
    pl = pipeline()
    doc = pl.get(arg)
    name = doc.meta.get("branch") or plan(pl, doc)[0]
    fetch()
    fast_forward(name)
    if not exists(name):
        die(f"{arg} has no branch {name} (./loom start {arg})")
    _, _, target = plan(pl, doc)
    if doc.kind == "thread":
        if doc.status != "production":
            die(f"{arg} is {doc.status}: only a finalized (production) thread can be closed."
                f"a dropped thread is set to dropped/parked by a human, then archived with ./loom drop {arg}")
        tasks = [t for t in loom.tasks_of(pl, doc) if loom.thread_of(pl, t) is doc]
        if not tasks:
            die(f"{arg} has no tasks (split tasks first: loom-planner)")
        if undone := [t.id for t in tasks if t.status != "done"]:
            die(f"tasks unfinished: {', '.join(undone)}")
        if unmerged := [t.id for t in tasks if t.meta.get("branch") and not t.meta.get("merged")]:
            die(f"task branches not merged: {', '.join(unmerged)} (./loom finish <TASK>)")
        verify(name)
    elif doc.kind == "task":
        if doc.status != "done":
            die(f"{arg} hasn't passed review yet (currently {doc.status})")
        autosquash(name, target)
        check_fb_commits(pl, doc, name, target)
        if target == MAIN:
            verify(name)
    check_conventions(doc, name, target)
    if loom_cli("hook", "branch:finish", "--id", arg, check=False) != 0:
        die("branch:finish hook didn't pass")
    merge(target, name, f"[{arg}] {doc.meta.get('title', '')}")
    sha = git("rev-parse", "--short", target)
    loom_cli("set", arg, f"merged={target}@{sha}", *(["status=done"] if doc.kind == "thread" else []))
    delete_branch(name, target if exists(target) else MAIN)


def cmd_drop(id_):
    pl = pipeline()
    doc = pl.get(id_)
    if doc.kind == "thread" and doc.status not in ("dropped", "parked"):
        die(f"{id_} is {doc.status}: dropping a thread is a human's decision; a human sets it to dropped or parked first (filling in decided_by)")
    if doc.kind == "task" and doc.status != "cancelled":
        die(f"{id_} is {doc.status}: set it to cancelled first")
    name = doc.meta.get("branch")
    if not name or not exists(name):
        die(f"{id_} has no branch")
    tag = f"archive/{name}"
    git("tag", tag, name)
    push(tag)
    loom_cli("set", id_, f"merged=dropped:{tag}")
    delete_branch(name)
    print(f"archived as tag {tag} (the exploration stays searchable), branch deleted")


def cmd_branches():
    pl = pipeline()
    by_branch = {d.meta["branch"]: d for d in pl.docs.values() if d.meta.get("branch")}
    print(f"main: {MAIN}  {git('log', '-1', '--format=%h %s', MAIN) if exists(MAIN) else '(missing)'}")
    wts = worktrees()
    heads = [b for b in git("for-each-ref", "--format=%(refname:short)", "refs/heads/").splitlines()
             if b not in (MAIN, "ledger")]
    if heads:
        print("In progress:")
    for b in heads:
        d = by_branch.get(b)
        info = f"{d.id} [{d.status}] {d.meta.get('title', '')}" if d else ""
        lag = f"  {n} behind {MAIN}" if exists(MAIN) and (n := behind(b, MAIN)) else ""
        wt = f"  @ {wts[b]}" if b in wts else ""
        print(f"  {b:<44} {info}{lag}{wt}")


def cmd_release(args):
    if len(args) != 2:
        die("usage: ./loom release <version> <BUILD-ID>")
    ver, bid = args
    pl = pipeline()
    b = pl.get(bid)
    if b.status != "triaged":
        die(f"{bid} is {b.status}: only builds that were playtested and fully triaged can become versions")
    feedback = loom.strip_comments(b.section("@feedback"))
    if crit := [l.strip() for l in feedback.splitlines() if re.match(r"^\s*-\s*FB-\d+", l) and "[critical]" in l]:
        die(f"{bid} has critical feedback; fix it and make a new build before releasing:\n  " + "\n  ".join(c[:60] for c in crit))
    commit = b.meta.get("commit", "")
    if not commit:
        die(f"{bid} has no commit")
    fetch()
    fast_forward(MAIN)
    if subprocess.run(["git", "merge-base", "--is-ancestor", commit, MAIN], cwd=ROOT).returncode != 0:
        die(f"{bid}'s commit {commit} isn't on {MAIN}")
    tag = f"v{ver}"
    git("tag", "-a", tag, "-m", f"release {ver} ({bid})", commit)
    push(tag)
    loom_cli("set", bid, f"release={tag}")
    print(f"released {tag} → {commit}")


def hook_build_ready():
    pl = pipeline()
    b = pl.get(os.environ["LOOM_ID"])
    commit = b.meta.get("commit", "")
    if not commit or subprocess.run(["git", "merge-base", "--is-ancestor", commit, MAIN], cwd=ROOT,
                                    capture_output=True).returncode != 0:
        die(f"builds must come from commits on {MAIN} (commit={commit or 'unset'}): first close the thread with ./loom finish, then build on {MAIN}")


# ------------------------------------------------------------------ judgment for rule loom.code-branch (exit code 0 = violation)
def guard_code(ev) -> bool:
    """Wrong branch for writing production code (game/ tools/ assets/): main, an unfinalized thread, an unclaimed task."""
    base = Path(ev.get("root") or ev.get("cwd") or os.getcwd())
    pl = None
    for raw in ev.get("paths") or []:
        p = Path(raw) if os.path.isabs(raw) else base / raw
        d = p.parent
        while not d.exists() and d != d.parent:
            d = d.parent
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=d, capture_output=True, text=True)
        if top.returncode:
            continue
        rel = os.path.relpath(p, top.stdout.strip()).replace(os.sep, "/")
        if rel.split("/", 1)[0] not in ("game", "tools", "assets"):
            continue
        branch = current_branch(d)
        if branch == MAIN and subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"], cwd=d,
                                             capture_output=True).returncode == 0:
            return True
        m = re.match(r"^(thread|task)/([A-Z]+-\d{4})", branch)
        if not m:
            continue
        pl = pl or pipeline()
        doc = pl.docs.get(m.group(2))
        if doc is None:                       # the branch name says it's a thread / a task, but the ledger doesn't have it: can't tell
            raise RuntimeError(f"{m.group(2)} not found in the ledger (check the ledger with ./loom ledger status)")
        if doc.kind == "thread" and doc.status != "production":
            return True
        if doc.kind == "task" and doc.status != "doing":
            return True
    return False


# The other branch rules (trunk, commit-id) depend only on config and are already rendered by ./loom sync into self-contained rule scripts; only judgments that read the ledger remain here.
GUARDS = {"code": guard_code}


def main(argv):
    if not argv:
        die("usage: ./loom -h (the module commands section)")
    cmd, rest = argv[0], argv[1:]
    flags = {a for a in rest if a.startswith("--")}
    args = [a for a in rest if not a.startswith("--")]
    opts = {}
    for key in ("--as", "--why", "--by"):
        if key in rest and rest.index(key) + 1 < len(rest):
            opts[key] = rest[rest.index(key) + 1]
            args.remove(opts[key])
    as_ = opts.get("--as")
    if cmd in ("start", "finish", "drop") and not args:
        die(f"usage: ./loom {cmd} <ID>")
    if cmd == "start":
        cmd_start(args[0], "--worktree" in flags, as_, "--takeover" in flags)
    elif cmd == "finish":
        cmd_finish(args[0])
    elif cmd == "drop":
        cmd_drop(args[0])
    elif cmd == "branches":
        cmd_branches()
    elif cmd == "release":
        cmd_release(args)
    elif cmd == "pluck":
        cmd_pluck(args, opts.get("--why", ""), opts.get("--by", ""))
    elif cmd == "hook-check":
        hook_check()
    elif cmd == "hook-build-ready":
        hook_build_ready()
    elif cmd == "guard":
        loom.guard_main(GUARDS, args[0] if args else "")
    else:
        die(f"unknown command {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
