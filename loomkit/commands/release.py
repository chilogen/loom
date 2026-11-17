"""./loom release <version> [<commit>]: tag a commit on main as a version, once every module's release hook accepts it (ledger/release.py)."""
from __future__ import annotations

from ..ledger.base import die, git, is_git
from ..ledger.registry import Registry
from ..ledger.release import cut, trunk_of


def cmd_release(reg: Registry, a):
    root = reg.root
    if not is_git(root):
        die("a version is a tag on a commit: this project isn't a git repository")
    main = trunk_of(reg)
    r = git("rev-parse", "-q", "--verify", f"{a.commit or main}^{{commit}}", cwd=root, check=False)
    if r.returncode != 0:
        die(f"no commit {a.commit or main}")
    commit = r.stdout.strip()
    if git("merge-base", "--is-ancestor", commit, main, cwd=root, check=False).returncode != 0:
        die(f"{commit[:12]} isn't on {main}: a version is cut only on what landed there")
    cut(reg, a.version, commit, dry_run=a.dry_run)
