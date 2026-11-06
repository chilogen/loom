"""Fix batches and commit audit: when a task covers several FBs, exactly one commit per FB; pulling one out of a batch; every commit on main has an ID;
A branch that changed team conventions needs human confirmation to merge."""
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loom  # noqa: E402
from gitops import *  # noqa: E402,F401,F403

ID_SUBJECT = re.compile(r"^\[([A-Z]+-\d{4})\]")


def fb_labels(pl, task) -> dict[str, str]:
    """Each FB of a task → how the commit message refers to it: FB-n if the number is unique in the batch, otherwise the full BUILD-x#FB-n."""
    refs = [(b.id, it["fields"]["id"]) for b, it in loom.task_fbs(pl, task)]
    nums = [n for _, n in refs]
    return {f"{b}#{n}": (n if nums.count(n) == 1 else f"{b}#{n}") for b, n in refs}


def mentions(subject: str, label: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(label)}(?!\d)", subject) is not None


def branch_commits(target, branch) -> list[tuple[str, str]]:
    out = git("log", "--no-merges", "--format=%H%x09%s", f"{target}..{branch}")
    return [tuple(l.split("\t", 1)) for l in out.splitlines() if "\t" in l]


def autosquash(branch, target):
    """Commits reworked with git commit --fixup after a review sent them back are folded into the commit they fix before merging."""
    if not any(s.startswith(("fixup! ", "squash! ", "amend! ")) for _, s in branch_commits(target, branch)):
        return
    with Checkout(branch) as wt:
        if git("status", "--porcelain", "--untracked-files=no", cwd=wt):
            die(f"the worktree {wt} of {branch} has uncommitted changes; can't autosquash")
        r = subprocess.run(["git", "rebase", "-q", "-i", "--autosquash", "--keep-base", "--rebase-merges", target],
                           cwd=wt, capture_output=True, text=True, env=dict(os.environ, GIT_SEQUENCE_EDITOR=":"))
        if r.returncode:
            subprocess.run(["git", "rebase", "--abort"], cwd=wt, capture_output=True)
            die(f"{branch}'s fixup commits won't fold back in (conflicts); aborted:\n{(r.stderr or r.stdout).strip()}\n"
                f"  on {branch}, run git rebase -i --autosquash --keep-base {target} by hand, resolve, and retry")
    force_push(branch)
    print(f"  ✓ {branch}: fixup commits folded back in")


def check_fb_commits(pl, task, branch, target):
    """Fix tasks: exactly one commit per FB, and each commit fixes only one FB."""
    labels = fb_labels(pl, task)
    if not labels:
        return
    commits = branch_commits(target, branch)
    problems = []
    for ref, label in labels.items():
        n = [s for _, s in commits if mentions(s, label)]
        if len(n) != 1:
            problems.append(f"{ref}: {len(n)} commits (should be exactly 1, with the commit message [{task.id}] {label} <description>)")
    for sha, s in commits:
        hit = [l for l in labels.values() if mentions(s, l)]
        if len(hit) != 1:
            problems.append(f"commit {sha[:8]} {s[:50]}: {'names no FB' if not hit else 'names several at once: ' + ', '.join(hit)}")
    if problems:
        die(f"{task.id} is a fix task: once merged into main, each FB must map to exactly one commit.\n  " + "\n  ".join(problems) +
            f"\n  merge several commits of the same FB: git rebase -i {target} (squash); rework with git commit --fixup <that FB's commit>")


def check_conventions(doc, branch, target):
    """The branch changed a team-wide convention (core config conventions): needs human confirmation before merging (convention_by)."""
    reg = loom.Registry(ROOT)
    pats = reg.module_config(reg.available["core"]).get("conventions", [])
    files = git("diff", "--name-only", f"{target}...{branch}").splitlines()
    hit = [f for f in files if any(fnmatch.fnmatch(f, p) for p in pats)]
    if hit and not doc.meta.get("convention_by"):
        die(f"{doc.id} changed team-wide conventions: {', '.join(hit)}. Conventions bind every teammate and Agent, so a human must confirm:"
            f"explain the change to a human; once the human agrees, LOOM_GATE_BY=<human> ./loom set {doc.id} convention_by=<human>, then finish")


# ------------------------------------------------------------------ ./loom pluck
def cmd_pluck(args, why, by):
    if len(args) != 2 or "#" not in args[1]:
        die("usage: ./loom pluck <TASK-ID> <BUILD-ID>#FB-n --why \"<review comment>\" [--by <your-name>]")
    task_id, ref = args
    pl = pipeline()
    task = pl.get(task_id)
    labels = fb_labels(pl, task)
    if ref not in labels:
        die(f"{task_id} doesn't include {ref} (it includes: {', '.join(labels) or 'none'})")
    if len(labels) == 1:
        die(f"{task_id} has only {ref} left: send the whole task back to the implementer instead of pulling it out")
    if not why:
        die("--why \"<why this one fails>\": recorded in the task's progress")
    branch = task.meta.get("branch")
    if branch and exists(branch):
        target = branch_target(pl, task)
        drop = [sha for sha, s in branch_commits(target, branch) if mentions(s, labels[ref])]
        if drop:
            with Checkout(branch) as wt:
                if git("status", "--porcelain", "--untracked-files=no", cwd=wt):
                    die(f"the worktree {wt} of {branch} has uncommitted changes; commit or discard them first")
                editor = f"{sys.executable} {Path(__file__).resolve()} drop-todo {' '.join(drop)}"
                r = subprocess.run(["git", "rebase", "-q", "-i", "--keep-base", "--rebase-merges", target], cwd=wt,
                                   capture_output=True, text=True, env=dict(os.environ, GIT_SEQUENCE_EDITOR=editor))
                if r.returncode:
                    subprocess.run(["git", "rebase", "--abort"], cwd=wt, capture_output=True)
                    die(f"conflict while removing {ref}'s commit (another FB's commit depends on it); aborted:\n{(r.stderr or r.stdout).strip()}")
            force_push(branch)
            print(f"  ✓ {branch}: removed {len(drop)} commits ({ref})")
    reg = loom.Registry(ROOT)
    reg.ledger.write(lambda: loom.unbundle(reg, task_id, ref, why, by or loom.actor()), f"{task_id} pull out {ref}")
    print(f"{ref} sent back to to-fix; the other FBs of {task_id} are reviewed and merged as usual")


def branch_target(pl, task):
    th = loom.thread_of(pl, task)
    if th and th.status == "production" and not th.meta.get("merged"):
        return th.meta.get("branch") or f"thread/{th.path.stem}"
    return MAIN


def drop_todo(shas, todo_file):
    """Sequence editor for git rebase -i: change pick to drop for these commits (and their fixups)."""
    p = Path(todo_file)
    out = []
    for line in p.read_text().splitlines():
        m = re.match(r"^(pick|fixup|squash)\s+([0-9a-f]+)\b", line)
        if m and any(s.startswith(m.group(2)) for s in shas):
            line = "drop" + line[len(m.group(1)):]
        out.append(line)
    p.write_text("\n".join(out) + "\n")


# ------------------------------------------------------------------ check hook: every commit on main has an ID
def hook_check():
    if subprocess.run(["git", "rev-parse", "--git-dir"], cwd=ROOT, capture_output=True).returncode or not exists(MAIN):
        return
    pl = pipeline()
    bad = []
    for line in git("log", "--first-parent", "--format=%h%x09%P%x09%s", MAIN).splitlines():
        sha, parents, subj = (line.split("\t", 2) + ["", ""])[:3]
        if not parents.strip():
            continue                                    # the repository's first commit
        m = ID_SUBJECT.match(subj)
        if not m or m.group(1) not in pl.docs:
            bad.append(f"{sha} {subj[:60]}")
    if bad:
        die(f"{len(bad)} commits on {MAIN} don't map to any deliverable ID ({MAIN} only takes merges from ./loom finish):\n  " + "\n  ".join(bad[:20]))


if __name__ == "__main__":
    if sys.argv[1:2] == ["drop-todo"]:
        drop_todo(sys.argv[2:-1], sys.argv[-1])
    elif sys.argv[1:2] == ["hook-check"]:
        hook_check()
