"""./loom upgrade: switch to another engine version.

Projects whose lock names a specific version (game repositories): change the lock; the only change in the project is one line in the lock, plus generated files reassembled by the new engine.
Projects whose lock says "the latest version" (the framework repository itself): the lock stays; cut a new version (an annotated tag) on the current commit; rolling back is also cutting a new version.
For the principle, see design/two-histories.md "Versions are tags, the lock doesn't write itself"."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from ..ledger.base import LATEST, VERSION_TAGS, die, git, loom_version, read_lock, today, write_lock
from ..ledger.branch import actor
from ..ledger.registry import Registry
from ..ledger.release import cut
from ..assembly.sync import WRAPPER_FILE


def _local(root: Path, source: str) -> Path | None:
    """If the source is a path ("." is this repository itself), return it; if it's a remote URL, return None."""
    if re.match(r"^[\w+.-]+://|^[\w.-]+@[\w.-]+:", source):
        return None
    d = root / Path(source).expanduser()
    if not d.is_dir():
        die(f"the engine source {source} doesn't exist")
    return d


def _vkey(name: str) -> tuple:
    return tuple(int(n) for n in re.findall(r"\d+", name))


def versions(root: Path, source: str) -> list[tuple[str, str]]:
    """Versions in the source: [(version, commit)], newest first."""
    local = _local(root, source)
    found: dict[str, str] = {}
    if local is not None:
        r = git("tag", "-l", VERSION_TAGS, "--format=%(refname:short) %(objectname) %(*objectname)", cwd=local)
        for line in r.stdout.splitlines():
            name, obj, *peeled = line.split()
            found[name] = peeled[0] if peeled else obj
    else:
        r = subprocess.run(["git", "ls-remote", "--tags", source], capture_output=True, text=True)
        if r.returncode != 0:
            die(f"can't ask {source} for its versions:\n{(r.stderr or r.stdout).strip()}")
        for line in r.stdout.splitlines():
            sha, ref = line.split("\t")
            name = ref.removeprefix("refs/tags/")
            if re.match(r"v\d", name):
                if name.endswith("^{}"):
                    found[name[:-3]] = sha
                else:
                    found.setdefault(name, sha)
    return sorted(found.items(), key=lambda v: _vkey(v[0]), reverse=True)


def resolve(root: Path, source: str, ref: str | None) -> tuple[str, str]:
    """The version to switch to: (version, commit). Defaults to the newest version in the source; if ref is a version, record the version, otherwise only its commit."""
    vs = versions(root, source)
    if not ref:
        if not vs:
            die(f"{source} has no versions yet (tags starting with v): give a commit with --ref")
        return vs[0]
    if ref in dict(vs):
        return ref, dict(vs)[ref]
    local = _local(root, source)
    if local is not None:
        r = git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}", cwd=local, check=False)
        if r.returncode != 0:
            die(f"{source} has no {ref}")
        return "", r.stdout.strip()
    if re.fullmatch(r"[0-9a-f]{40}", ref):
        return "", ref
    r = subprocess.run(["git", "ls-remote", source, ref], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        die(f"can't ask {source} for {ref}:\n{(r.stderr or r.stdout).strip()}")
    return "", r.stdout.split()[0]


def cmd_upgrade(reg: Registry, a):
    root = reg.root
    old_source, old_version, old = read_lock(root)
    if old_version == LATEST and not a.source:
        return release(reg, a, old_source)
    source = a.source or old_source
    if not source:
        die("this project has no lock yet (loom.lock): give where the engine comes from with --source")
    version, new = resolve(root, source, a.ref)
    if (source, version, new) == (old_source, old_version, old):
        if not a.dry_run:
            _run_upgraded(root, version, new, old)
        print(f"already at {version or new[:12]} of {source}; nothing to switch to")
        return
    print(f"engine {old_version or old[:12] or '(none)'} → {version or new[:12]} ({source})")
    if a.dry_run:
        print("(--dry-run) nothing changed")
        return
    write_lock(root, source, version, new)
    sys.stdout.flush()
    loom = str(root / WRAPPER_FILE)                     # continue with the new version: it fetches the engine by the new lock, reassembles generated files and checks
    r = subprocess.run([loom, "version"], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        write_lock(root, old_source, old_version, old)
        die(f"the new version can't be fetched or won't run; the lock wasn't changed:\n{(r.stderr or r.stdout).strip()}")
    print(f"Loom {loom_version()} → {r.stdout.splitlines()[0].removeprefix('Loom ')}")
    sys.stdout.flush()
    subprocess.run([loom, "sync"], cwd=root, check=True)
    subprocess.run([loom, "check"], cwd=root, check=True)
    _run_upgraded(root, version, new, old)


def _run_upgraded(root: Path, version: str, new: str, old: str):
    loom = str(root / WRAPPER_FILE)
    env = dict(os.environ, LOOM_UPGRADE_VERSION=version, LOOM_UPGRADE_COMMIT=new, LOOM_UPGRADE_OLD_COMMIT=old)
    r = subprocess.run([loom, "hook", "upgraded"], cwd=root, env=env, capture_output=True, text=True)
    if r.returncode:
        die("the engine was upgraded, but snag outcome reconciliation failed; rerun `./loom upgrade`:\n"
            + (r.stderr or r.stdout).strip())
    if r.stdout.strip():
        print(r.stdout.strip())


# ---------------------------------------------------------------- lock says "latest version": cut a new version
def _bump(latest: str) -> str:
    nums = list(_vkey(latest)) or [0, 0, 0]
    nums += [0] * (3 - len(nums))
    nums[-1] += 1
    return "v" + ".".join(map(str, nums))


def _assembled_by(root: Path, commit: str) -> str:
    """Whether the generated files in the current commit were assembled by this commit's engine: run sync --check with its own engine. Returns a description if not up to date, empty string if up to date."""
    with tempfile.TemporaryDirectory() as tmp:
        engine = Path(tmp) / "engine"
        r = subprocess.run(["sh", "-c", 'mkdir "$2" && git archive --format=tar "$1" | tar -x -C "$2"', "-", commit, str(engine)],
                           cwd=root, capture_output=True, text=True)
        if r.returncode != 0:
            die(f"can't extract the engine at commit {commit[:12]}:\n{(r.stderr or r.stdout).strip()}")
        env = {k: v for k, v in os.environ.items() if k not in ("LOOM_ENGINE", "LOOM_VERSION", "LOOM_COMMIT")}
        r = subprocess.run([sys.executable, str(engine / "loom.py"), "--root", str(root), "sync", "--check"],
                           cwd=root, env=env, capture_output=True, text=True)
        return "" if r.returncode == 0 else (r.stdout + r.stderr).strip()


def release(reg: Registry, a, source: str):
    """Cut the framework's next version on the current commit, through the same release as ./loom release (ledger/release.py):
    the modules' release conditions decide, and this adds only what an engine version needs — generated files assembled by it."""
    repo = _local(reg.root, source)
    if repo is None:
        die(f"the lock says use the latest version of {source}: versions can only be cut inside this repository itself")
    vs = versions(reg.root, source)
    latest, latest_commit = vs[0] if vs else ("", "")
    name = a.name or _bump(latest)
    if name in dict(vs):
        die(f"version {name} already exists")
    if a.ref:                                                   # rollback: cut a new version pointing to an existing one
        if a.ref not in dict(vs):
            die(f"{a.ref} isn't an existing version. New versions are only cut on the current commit; giving an existing version to --ref rolls back to it")
        target = dict(vs)[a.ref]
        print(f"version {latest or '(none)'} → {name} ({target[:12]})")
        if a.dry_run:
            print("(--dry-run) nothing changed")
            return
        basis = f"rollback to {a.ref} ({target[:12]}), already verified when it was cut"
        git("tag", "-a", name, "-m", f"Loom {name}\n\nDate: {today()}\nWho: {actor()}\nBasis: {basis}\n", target, cwd=repo)
    else:
        dirty = git("status", "--porcelain", "--untracked-files=no", cwd=repo).stdout.strip()
        if dirty:
            die(f"the workspace has uncommitted changes; versions are only cut on commits:\n{dirty}")
        target = git("rev-parse", "HEAD", cwd=repo).stdout.strip()
        if target == latest_commit:
            print(f"the current commit is already the latest version {latest}; nothing to cut")
            return
        if stale := _assembled_by(repo, target):
            die(f"the generated files weren't assembled by this version, so no new version was cut: first sync with this version's engine (python3 loom.py --root . sync) and commit\n{stale}")
        print(f"version {latest or '(none)'} → {name} ({target[:12]})")
        cut(reg, name, target, checked=["generated files assembled by this version"], dry_run=a.dry_run)
        if a.dry_run:
            return
    print(f"cut {name}: this machine uses it the next time ./loom runs; after pushing the tag (git push origin {name}), other machines use it once they get it")
