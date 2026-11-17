"""Framework repository side: loom init generates a project; the global loom command, inside a project, hands off to the project's own ./loom (which finds its engine by the lock)."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from ..ledger.base import LOCK, LOOM_DIR, die, engine_dir_as_invoked, engine_identity, git, is_git, load_config, loom_version, write_lock
from ..ledger.module import Module, read_module
from ..ledger.registry import Registry
from ..assembly.scaffold import copy_scaffold
from ..assembly.sync import WRAPPER_FILE, wrapper
from .modules import write_modules_list


def find_project(start: Path) -> Path | None:
    for d in (start, *start.parents):
        if (d / LOCK).is_file() and (d / WRAPPER_FILE).is_file():
            return d
    return None


def delegate_to_project(argv: list[str]):
    """When the global loom (loom.py in the framework repository) runs inside a project, hand off to the project's ./loom: it runs the version its lock points to."""
    if "--root" in argv or (argv and argv[0] == "init"):
        return
    proj = find_project(Path.cwd())
    if proj:
        os.execv(str(proj / WRAPPER_FILE), [str(proj / WRAPPER_FILE), *argv])
    if argv and argv[0] not in ("-h", "--help", "version"):
        die("this isn't a Loom project. Create one: loom init <dir>")


def find_practice(practice: str) -> Module:
    """Which practice a new project uses: the name of an upstream module, or a module directory (it becomes this project's own extension)."""
    src = Path(practice).expanduser()
    if (src / "module.toml").is_file():
        return read_module(src.resolve(), "extension")
    m = read_module(LOOM_DIR / "modules" / practice, "upstream")
    if not m:
        names = ", ".join(sorted(d.name for d in (LOOM_DIR / "modules").iterdir() if d.is_dir()))
        die(f"no practice {practice!r}: give the name of an upstream module ({names}), or a module directory")
    return m


def check_practice(practice: Module):
    """The modules a practice needs come from its scaffold; a practice whose requirements its scaffold can't enable is refused before anything is created."""
    upstream = {d.name: m for d in sorted((LOOM_DIR / "modules").iterdir()) if (m := read_module(d, "upstream"))}
    f = practice.dir / "scaffold" / "loom.toml"
    names = list(tomllib.loads(f.read_text(encoding="utf-8")).get("modules", [])) if f.is_file() else []
    enabled = {"core", practice.name, *names}
    for n in names:
        if n not in upstream:
            die(f"practice {practice.name} enables module {n!r}, which doesn't exist (available: {', '.join(sorted(upstream))})")
    for m in [practice, *(upstream[n] for n in names)]:
        for r in m.data.get("requires", []):
            if r not in enabled:
                why = "which its scaffold doesn't enable" if r in upstream else "which doesn't exist"
                die(f"practice {practice.name} can't be enabled: {m.name} requires module {r!r}, {why}")


def lay_practice(root: Path, practice: Module) -> Module:
    if practice.origin != "extension":
        return practice
    dst = root / "project" / "extensions" / practice.name
    shutil.copytree(practice.dir, dst)
    return read_module(dst, "extension")


def cmd_init(reg: Registry, a):
    if not is_git(LOOM_DIR):
        die(f"loom init must run from a checkout of the framework repository ({LOOM_DIR} isn't a git repository): a new project's lock records one of its commits")
    root = Path(a.dir).expanduser().resolve()
    if root.exists() and any(root.iterdir()):
        die(f"{root} isn't an empty directory")
    practice = find_practice(a.practice)
    check_practice(practice)
    root.mkdir(parents=True, exist_ok=True)

    practice = lay_practice(root, practice)
    copy_scaffold(practice, root, quiet=True)                       # the scaffold is given by the practice
    copy_scaffold(read_module(LOOM_DIR / "core", "core"), root, quiet=True)   # what it doesn't give (loom.toml etc.) is filled in by core
    names = load_config(root).get("modules", [])
    if practice.origin == "upstream" and practice.name not in names:
        write_modules_list(root, [practice.name, *names])
    for m in Registry(root).enabled:
        copy_scaffold(m, root, quiet=True)

    if not is_git(root):
        git("init", "-q", "-b", "main", cwd=root)
    # Lock: this checkout's current version and commit (only the commit if there's no version tag on it).
    # First fetch the engine once from this checkout (it surely has this commit), then record the source as an address other machines can reach
    version, commit = engine_identity(LOOM_DIR)
    source = str(engine_dir_as_invoked())                        # as invoked, not symlink-resolved: the lock names the path it was given
    write_lock(root, source, version, commit)
    loom = root / WRAPPER_FILE
    loom.write_bytes(wrapper())
    loom.chmod(0o755)
    subprocess.run([str(loom), "sync"], check=True, stdout=subprocess.DEVNULL)
    origin = git("remote", "get-url", "origin", cwd=LOOM_DIR, check=False).stdout.strip()
    write_lock(root, origin or source, version, commit)

    git("add", "-A", cwd=root)
    if subprocess.run(["git", "commit", "-q", "-m", "Initialize Loom project"], cwd=root).returncode != 0:
        print("! initial commit failed (most likely git user.name / user.email isn't configured): configure them, then git add -A && git commit in the new repository")
    print(f"created Loom project {root} (Loom {loom_version()}, practice {practice.name})\n"
          f"Next: cd {root} and open your Agent there (say /loom in Claude Code; have other Agents run ./loom guide); it will walk you through getting started.")
