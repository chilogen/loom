"""Framework repository side: loom init generates a project; the global loom command, inside a project, hands off to the project's own ./loom (which finds its engine by the lock)."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from ..ledger.base import LOCK, LOOM_DIR, die, engine_dir_as_invoked, engine_identity, git, is_git, loom_version, write_lock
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


def upstream_modules() -> dict[str, Module]:
    return {d.name: m for d in sorted((LOOM_DIR / "modules").iterdir()) if (m := read_module(d, "upstream"))}


def practice_modules(practice: Module) -> list[str]:
    """The upstream modules explicitly enabled by a practice's scaffold."""
    f = practice.dir / "scaffold" / "loom.toml"
    return list(tomllib.loads(f.read_text(encoding="utf-8")).get("modules", [])) if f.is_file() else []


def capability_selection(practice: Module, with_: list[str], without: list[str]):
    """Resolve and validate base, relevant, recommended and selected upstream modules before init writes anything."""
    upstream = upstream_modules()
    names = practice_modules(practice)
    base = list(dict.fromkeys(([practice.name] if practice.origin == "upstream" and practice.name not in names else []) + names))
    init = practice.data.get("init", {})
    relevant = list(init.get("capabilities", []))
    recommended = list(init.get("recommended", []))
    choices = ", ".join(relevant) or "none"

    for n in names:
        if n not in upstream:
            die(f"practice {practice.name} enables module {n!r}, which doesn't exist (available: {', '.join(sorted(upstream))})")
    invalid = [n for n in relevant if n not in upstream]
    if invalid:
        die(f"practice {practice.name} names nonexistent init capabilities: {', '.join(invalid)}")
    if duplicates := sorted({n for n in relevant if relevant.count(n) > 1}):
        die(f"practice {practice.name} repeats init capabilities: {', '.join(duplicates)}")
    if already_base := [n for n in relevant if n in {"core", practice.name, *base}]:
        die(f"practice {practice.name} lists base modules as optional init capabilities: {', '.join(already_base)}")
    if invalid := [n for n in recommended if n not in relevant]:
        die(f"practice {practice.name} recommends capabilities not in its init catalog: {', '.join(invalid)}")
    if overlap := sorted(set(with_) & set(without)):
        die(f"{', '.join(overlap)} given in both --with and --without (relevant capabilities: {choices})")
    if removed := [n for n in without if n in {"core", practice.name, *base}]:
        die(f"can't remove base module {', '.join(removed)} with --without (relevant capabilities: {choices})")
    unknown = [n for n in [*with_, *without] if n not in relevant]
    if unknown:
        die(f"not a relevant capability for practice {practice.name}: {', '.join(unknown)} (relevant capabilities: {choices})")

    selected_optional = [n for n in relevant if (n in recommended or n in with_) and n not in without]
    selected = list(dict.fromkeys([*base, *selected_optional]))
    enabled = {"core", practice.name, *selected}
    for m in [practice, *(upstream[n] for n in selected)]:
        for r in m.data.get("requires", []):
            if r not in enabled:
                why = "which isn't selected" if r in upstream else "which doesn't exist"
                die(f"practice {practice.name} can't enable {m.name}: it requires module {r!r}, {why} (relevant capabilities: {choices})")
    return upstream, base, relevant, recommended, selected


def show_capabilities(practice: Module, upstream: dict[str, Module], base: list[str], relevant: list[str],
                      recommended: list[str], selected: list[str]):
    """The init-time view: the choice, each capability's own description, and the later enable path."""
    print(f"Capabilities for practice {practice.name}:")
    base_modules = [practice, *(upstream[n] for n in base if n != practice.name)]
    for m in base_modules:
        print(f"  base enabled        {m.name:<20} {m.summary}")
    for n in relevant:
        m = upstream[n]
        if n in selected:
            status = "recommended enabled" if n in recommended else "enabled"
            action = ""
        else:
            status = "available not enabled"
            action = f" (loom enable {n})"
        print(f"  {status:<19} {n:<20} {m.summary}{action}")
        if m.data.get("setup"):
            print(f"      setup: {m.data['setup']}")


def lay_practice(root: Path, practice: Module) -> Module:
    if practice.origin != "extension":
        return practice
    dst = root / "project" / "extensions" / practice.name
    shutil.copytree(practice.dir, dst)
    return read_module(dst, "extension")


def cmd_init(reg: Registry, a):
    if not is_git(LOOM_DIR):
        die(f"loom init must run from a checkout of the framework repository ({LOOM_DIR} isn't a git repository): a new project's lock records one of its commits")
    practice = find_practice(a.practice)
    upstream, base, relevant, recommended, selected = capability_selection(practice, a.with_, a.without)
    if a.list_capabilities:
        show_capabilities(practice, upstream, base, relevant, recommended, selected)
        return
    if not a.dir:
        die("loom init needs <dir>, unless --list-capabilities is used")
    root = Path(a.dir).expanduser().resolve()
    if root.exists() and any(root.iterdir()):
        die(f"{root} isn't an empty directory")
    root.mkdir(parents=True, exist_ok=True)

    practice = lay_practice(root, practice)
    copy_scaffold(practice, root, quiet=True)                       # the scaffold is given by the practice
    copy_scaffold(read_module(LOOM_DIR / "core", "core"), root, quiet=True)   # what it doesn't give (loom.toml etc.) is filled in by core
    write_modules_list(root, selected)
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
    show_capabilities(practice, upstream, base, relevant, recommended, selected)
    print(f"\ncreated Loom project {root} (Loom {loom_version()}, practice {practice.name})\n"
          f"Next: cd {root} and open your Agent there (say /loom in Claude Code; have other Agents run ./loom guide); it will walk you through getting started.")
