"""build:feedback: every observation names the commit actually played, and it must be this build's; one played elsewhere belongs to that commit's build."""
import os
import sys

import loom
from builds import commit_of, items

reg = loom.project()
pl = loom.Pipeline(reg)
build = pl.get(os.environ["LOOM_ID"])
own = commit_of(reg.root, str(build.meta.get("commit") or ""))
if other := [f for f in items(pl, build, "observation") if commit_of(reg.root, f["commit"]) != own or not own]:
    sys.exit("\n".join(f"{f['by']} played {f['commit']}, but {build.id} is {own or 'no commit'}: "
                       "record it on a build of the commit played" for f in other))
