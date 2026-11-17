"""release: the commit is a triaged build's, with its triage current, every feedback item given a destination, and none critical."""
import os
import sys

import loom
from builds import commit_of, why_not_cleared

reg = loom.project()
pl = loom.Pipeline(reg)
commit = commit_of(reg.root, os.environ.get("LOOM_RELEASE_COMMIT", ""))
builds = [b for b in pl.of("build") if commit and commit_of(reg.root, str(b.meta.get("commit") or "")) == commit]
if not builds:
    sys.exit(f"no build of {commit[:12] or 'this commit'} was played and triaged (./loom new build \"<version>\", then set commit={commit[:12]})")
reasons = {b.id: why_not_cleared(pl, b) for b in builds}
if all(reasons.values()):
    sys.exit("\n".join(r for b in builds for r in reasons[b.id]))
