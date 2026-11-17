"""build:ready: a build is made of a commit on main, so what is played and judged is what landed."""
import os
import subprocess
import sys

import loom
from builds import commit_of

reg = loom.project()
build = loom.Pipeline(reg).get(os.environ["LOOM_ID"])
main, given = loom.trunk_of(reg), str(build.meta.get("commit") or "")
commit = commit_of(reg.root, given)
if not commit or subprocess.run(["git", "merge-base", "--is-ancestor", commit, main], cwd=reg.root).returncode != 0:
    sys.exit(f"{build.id}'s commit {given} isn't on {main}: a build is made only of what landed there")
