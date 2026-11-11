"""Audit before merging: every commit on main has an ID; a branch that changed team conventions needs human confirmation to merge."""
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loom  # noqa: E402
from gitops import *  # noqa: E402,F401,F403

ID_SUBJECT = re.compile(r"^\[([A-Z]+-\d{4})\]")


def check_conventions(doc, branch, target):
    """The branch changed a team-wide convention (core config conventions): needs human confirmation before merging (convention_by)."""
    reg = loom.Registry(ROOT)
    pats = reg.module_config(reg.available["core"]).get("conventions", [])
    files = git("diff", "--name-only", f"{target}...{branch}").splitlines()
    hit = [f for f in files if any(fnmatch.fnmatch(f, p) for p in pats)]
    if hit and not doc.meta.get("convention_by"):
        die(f"{doc.id} changed team-wide conventions: {', '.join(hit)}. Conventions bind every teammate and Agent, so a human must confirm:"
            f"explain the change to a human; once the human agrees, LOOM_GATE_BY=<human> ./loom set {doc.id} convention_by=<human>, then finish")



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
