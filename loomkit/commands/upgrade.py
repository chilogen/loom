"""./loom upgrade: upgrade the project's .loom/ from the upstream framework repository."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from ..ledger.base import (
    FRAMEWORK_PAYLOAD, LOOM_DIR, die, install_framework, is_framework, load_lock, loom_version, save_lock,
)
from ..ledger.registry import Registry


# ====================================================================== upgrades
def commits_since(src: Path, old_commit: str) -> str:
    """Upstream commit titles from the installed commit to now; empty string if it can't be computed (no commit recorded, or not found in upstream history)."""
    if not old_commit:
        return ""
    r = subprocess.run(["git", "log", "--format=- %s", f"{old_commit}..HEAD", "--", *FRAMEWORK_PAYLOAD],
                       cwd=src, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def cmd_upgrade(reg: Registry, a):
    root = reg.root
    up = reg.config.get("upstream", {})
    source = a.source or up.get("source")
    ref = a.ref or up.get("ref")
    if not source:
        die("no upstream configured: fill in source under [upstream] in loom.toml, or use --source")
    if not a.force and (root / ".git").exists():
        dirty = subprocess.run(["git", "status", "--porcelain", "--", ".loom"], cwd=root,
                               capture_output=True, text=True).stdout.strip()
        if dirty:
            die(".loom/ has local changes. .loom/ belongs to upstream; put project customizations in project/extensions/.\n"
                "  If this is an improvement meant for upstream, commit it to the upstream repository first; to discard it, add --force.\n" + dirty)
    tmp = Path(tempfile.mkdtemp(prefix="loom-upgrade-"))
    try:
        if Path(source).expanduser().is_dir():
            src = Path(source).expanduser().resolve()
        else:
            cmd = ["git", "clone", "--quiet"] + (["--branch", ref] if ref else []) + [source, str(tmp / "src")]
            if subprocess.run(cmd).returncode != 0:
                die("failed to pull upstream")
            src = tmp / "src"
        new = src
        if not is_framework(new):
            die(f"{source} isn't a Loom framework repository (no loom.py and core/ at its root)")
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=src, capture_output=True, text=True).stdout.strip()
        lock = load_lock(root)
        old_v, new_v = loom_version(), loom_version(new)
        old_mods = {d.name for d in (LOOM_DIR / "modules").iterdir()} if (LOOM_DIR / "modules").is_dir() else set()
        new_mods = {d.name for d in (new / "modules").iterdir()} if (new / "modules").is_dir() else set()
        applied = set(lock.get("migrations", []))
        pending = sorted(p for p in (new / "migrations").glob("*.py") if p.stem not in applied) \
            if (new / "migrations").is_dir() else []

        print(f"Loom {old_v} → {new_v} ({source}{'@' + commit if commit else ''})")
        if log := commits_since(src, lock.get("commit", "")):
            print("\n" + log + "\n")
        if added := sorted(new_mods - old_mods):
            print("New modules available: " + ", ".join(added) + " (enable with loom enable <name>)")
        if removed := sorted(old_mods - new_mods):
            print("Modules removed upstream: " + ", ".join(removed))
            if gone := [n for n in reg.config.get("modules", []) if n in removed]:
                print(f"⚠ enabled modules will become unavailable: {', '.join(gone)}; after upgrading, loom disable them or move them to project/extensions/")
        if pending:
            print("Pending migrations: " + ", ".join(p.stem for p in pending))
        if a.dry_run:
            print("\n(--dry-run) nothing changed")
            return
        install_framework(new, LOOM_DIR)
        for p in pending:
            print(f"  ↳ migration {p.stem}")
            r = subprocess.run([sys.executable, "-I", str(LOOM_DIR / "migrations" / p.name), str(root)], cwd=root)
            if r.returncode != 0:
                die(f"migration {p.stem} failed; fix it and rerun ./loom upgrade --source {LOOM_DIR} (local) to continue")
            applied.add(p.stem)
            lock["migrations"] = sorted(applied)
            save_lock(root, lock)
        lock.update(source=source, ref=ref or "", commit=commit, version=new_v, migrations=sorted(applied))
        save_lock(root, lock)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # Continue with the new version of loom
    sys.stdout.flush()
    subprocess.run([sys.executable, str(LOOM_DIR / "loom.py"), "--root", str(root), "sync"])
    subprocess.run([sys.executable, str(LOOM_DIR / "loom.py"), "--root", str(root), "check"])
