"""Condition on releasing (./loom release, and ./loom upgrade cutting the framework's version): the commit was landed by the completion entry, which ran the full suite on exactly it.
A landing commit carries the deliverable's pointer (Loom-Id, loomkit/ledger/merge.py); a commit made straight on main doesn't. No scenario runs here."""
import os
import subprocess
import sys

root = os.environ["LOOM_ROOT"]
commit = os.environ.get("LOOM_RELEASE_COMMIT") or "HEAD"
r = subprocess.run(["git", "show", "-s", "--format=%h %s%x00%(trailers:key=Loom-Id,valueonly)", commit],
                   cwd=root, capture_output=True, text=True)
if r.returncode != 0:
    sys.exit(f"can't read commit {commit}:\n{r.stderr.strip()}")
subject, ids = r.stdout.split("\0", 1)
if not ids.strip():
    sys.exit(f"{subject} wasn't landed: main changes only by landing, so land the change as a requirement or a defect "
             "(its scenarios run once, when it lands), then cut the version on what landed")
