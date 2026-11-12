"""Framework repository side: loom init generates a game repository; the global loom command, inside a game repository, hands off to the project's own .loom/."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from ..ledger.base import IN_PROJECT, LOOM_DIR, die, install_framework, load_lock, loom_version, save_lock
from ..ledger.module import read_module
from ..ledger.registry import Registry
from ..assembly.scaffold import copy_scaffold


def find_project(start: Path) -> Path | None:
    for d in (start, *start.parents):
        if (d / ".loom" / "loom.py").is_file():
            return d
    return None


def delegate_to_project(argv: list[str]):
    """When the global loom (loom.py in the framework repository) runs inside a game repository, hand off to the .loom/ version the project locked."""
    if IN_PROJECT or "--root" in argv or (argv and argv[0] == "init"):
        return
    proj = find_project(Path.cwd())
    if proj:
        os.execv(sys.executable, [sys.executable, str(proj / ".loom" / "loom.py"), *argv])
    if argv and argv[0] not in ("-h", "--help", "version"):
        die("this isn't a Loom game repository. Create one: loom init <dir>")


def upstream_source() -> str:
    """Where a game repository pulls the framework from when upgrading: the framework repository's origin if it has one (usable on every machine in the team), otherwise the local path."""
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=LOOM_DIR, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else str(LOOM_DIR)


def cmd_init(reg: Registry, a):
    if IN_PROJECT:
        die("loom init is run by the installed loom command (loom.py in the framework repository), not inside a game repository")
    root = Path(a.dir).expanduser().resolve()
    if root.exists() and any(root.iterdir()):
        die(f"{root} isn't an empty directory")
    root.mkdir(parents=True, exist_ok=True)

    install_framework(LOOM_DIR, root / ".loom")
    core = read_module(LOOM_DIR / "core", "core")
    copy_scaffold(core, root, quiet=True)
    toml = root / "loom.toml"
    text = toml.read_text(encoding="utf-8")
    src = upstream_source().replace("\\", "\\\\").replace('"', '\\"')
    text, n = re.subn(r'^source = ""', f'source = "{src}"', text, count=1, flags=re.M)
    if n != 1:
        die("core/scaffold/loom.toml is missing [upstream] source = \"\"")
    toml.write_text(text, encoding="utf-8")
    for m in Registry(root).enabled:
        copy_scaffold(m, root, quiet=True)

    if subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True).returncode != 0:
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=True)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=LOOM_DIR, capture_output=True, text=True).stdout.strip()
    py = [sys.executable, str(root / ".loom" / "loom.py"), "--root", str(root)]
    subprocess.run([*py, "sync"], check=True, stdout=subprocess.DEVNULL)
    lock = load_lock(root)
    lock.update(source=upstream_source(), ref="main", commit=commit, version=loom_version())
    save_lock(root, lock)

    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    if subprocess.run(["git", "commit", "-q", "-m", "Initialize Loom game project"], cwd=root).returncode != 0:
        print("! initial commit failed (most likely git user.name / user.email isn't configured): configure them, then git add -A && git commit in the new repository")
    print(f"created Loom game repository {root} (Loom {loom_version()})\n"
          f"Next: cd {root} and open your Agent there (say /loom in Claude Code; have other Agents run ./loom guide); it will walk you through getting started.")
