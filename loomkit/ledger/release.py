"""Release: a version is an annotated tag on a commit, cut only after every enabled module's release hook accepts that commit.
Modules add conditions here (landed, a cleared playtest build…), never a release command of their own; ./loom release and,
in the framework repository, ./loom upgrade both cut through cut()."""
from __future__ import annotations

from typing import TYPE_CHECKING

from .base import die, git, today
from .branch import actor

if TYPE_CHECKING:
    from .registry import Registry

RELEASE = "release"


def trunk_of(reg: "Registry") -> str:
    """The branch work lands on: what a kind's merge declares (main by default)."""
    return next((str(k["merge"].get("into", "main")) for k in reg.kinds.values() if k.get("merge")), "main")


def conditions(reg: "Registry") -> list[str]:
    """What every release must satisfy, as the modules describe their release hooks."""
    return [h.get("description", h["run"]) for _, h, _, _ in reg.hooks_at(RELEASE, None, None)]


def cut(reg: "Registry", version: str, commit: str, checked: list[str] | None = None, dry_run=False):
    """Tag commit as version once every release hook accepts it (they see LOOM_RELEASE_VERSION and LOOM_RELEASE_COMMIT); refused, nothing is tagged.
    checked: what the caller already verified, recorded in the tag's basis with the modules' conditions."""
    root = reg.root
    env = {"LOOM_RELEASE_VERSION": version, "LOOM_RELEASE_COMMIT": commit}
    existing = git("rev-parse", "-q", "--verify", f"refs/tags/{version}^{{commit}}", cwd=root, check=False)
    if existing.returncode == 0:
        if existing.stdout.strip() != commit:
            die(f"version {version} already exists on {existing.stdout.strip()[:12]}, not {commit[:12]}")
        if fails := reg.run_hooks("released", quiet=True, env=env):
            die(f"{version} already exists, but released reconciliation still failed:\n" + "\n".join("  " + f for f in fails))
        print(f"reconciled already-cut {version} on {commit[:12]}")
        return
    if fails := reg.run_hooks(RELEASE, quiet=True, env=env):
        die(f"{version} not cut on {commit[:12]}:\n" + "\n".join("  " + f for f in fails))
    basis = ", ".join((checked or []) + conditions(reg)) or "no module sets a condition on releasing"
    if dry_run:
        print(f"(--dry-run) {version} would be cut on {commit[:12]}; nothing changed")
        return
    git("tag", "-a", version, "-m", f"{version}\n\nDate: {today()}\nWho: {actor()}\nBasis: {basis}\n", commit, cwd=root)
    print(f"cut {version} on {commit[:12]} ({basis})")
    if fails := reg.run_hooks("released", quiet=True, env=env):
        die(f"{version} was cut, but its released reconciliation failed; rerun the release reconciliation before continuing:\n"
            + "\n".join("  " + f for f in fails))
