"""Assembly and module management: generate AGENTS.md / .claude / the rules pack, jit-rules bridge."""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import datetime as _dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("Loom needs Python 3.11+ (it uses the standard library's tomllib)")

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .registry import *  # noqa: F401,F403
from .pipeline import *  # noqa: F401,F403
from .harness import flow_name, harness_outputs


# ====================================================================== module commands
def cmd_modules(reg: Registry, a):
    on = {m.name for m in reg.enabled}
    for n, m in reg.available.items():
        mark = "●" if n in on else "○"
        print(f"{mark} {n:<20} {m.origin:<10} v{m.data.get('version', '?'):<7} {m.summary}")
        for r in m.rules():
            print(f"      rule {r.stem:<26} {rule_title(r)}")
    if cmds := [n for n, c in reg.commands.items() if not c.get("hidden")]:
        print("\nModule commands: " + "  ".join(f"loom {n}" for n in cmds))
    print("\n● enabled  ○ available (loom enable <name>); extension = a project extension in project/extensions/, always enabled")


def write_modules_list(root: Path, names: list[str]):
    f = root / "loom.toml"
    text = f.read_text(encoding="utf-8")
    new = "modules = [" + ", ".join(f'"{n}"' for n in names) + "]"
    if re.search(r"^modules\s*=.*$", text, flags=re.M):
        text = re.sub(r"^modules\s*=.*$", new, text, count=1, flags=re.M)
    else:
        text = new + "\n" + text
    f.write_text(text, encoding="utf-8")


def copy_scaffold(m: Module, root: Path, quiet=False):
    """A module's scaffold/ is copied to the project root (skipping files that already exist) and belongs to the project from then on."""
    scaffold = m.dir / "scaffold"
    if scaffold.is_dir():
        for p in sorted(scaffold.rglob("*")):
            if p.is_file():
                dst = root / p.relative_to(scaffold)
                if not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, dst)
                    if not quiet:
                        print(f"  + {dst.relative_to(root)} (project file, edit freely)")


def cmd_enable(reg: Registry, a):
    m = reg.available.get(a.name)
    if not m:
        die(f"no module {a.name} (see loom modules)")
    if m.origin != "upstream":
        die(f"{a.name} is {m.origin}; no need to enable it")
    names = list(reg.config.get("modules", []))
    for r in m.data.get("requires", []):
        if r != "core" and r not in names:
            die(f"{a.name} depends on {r}; run loom enable {r} first")
    if a.name not in names:
        names.append(a.name)
        write_modules_list(reg.root, names)
    copy_scaffold(m, reg.root)
    print(f"enabled {a.name}")
    if m.data.get("setup"):
        print(f"Next: {m.data['setup']}")
    sync(Registry(reg.root))


def cmd_disable(reg: Registry, a):
    names = [n for n in reg.config.get("modules", []) if n != a.name]
    dependents = [m.name for m in reg.enabled if a.name in m.data.get("requires", []) and m.name != a.name]
    if dependents:
        die(f"{', '.join(dependents)} depend on {a.name}")
    write_modules_list(reg.root, names)
    print(f"disabled {a.name} (the project files and deliverables it produced are left untouched)")
    sync(Registry(reg.root))


def cmd_hook(reg: Registry, a):
    pl = Pipeline(reg)
    doc = pl.get(a.id) if a.id else None
    fails = reg.run_hooks(a.point, doc)
    for f in fails:
        print("FAIL " + f)
    return 1 if fails else 0


# ---------------------------------------------------------------- sync
WRAPPER = """#!/bin/sh
# {header}
exec python3 "$(dirname "$0")/.loom/loom.py" "$@"
"""


RULES_PACK = ".jitr/loom"       # jit-rules rules pack: assembled from each module's rules/, referenced in the profile by the relative path "loom"


RULE_SLOT = re.compile(r"\{\{\s*([\w.:/-]+?)(?:\|(\w+))?\s*\}\}")


def rule_title(path: Path) -> str:
    m = re.search(r"^title:\s*(.+)$", path.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


def render_rule(reg: Registry, m: Module, path: Path) -> str:
    """Replace placeholders in rules with assembly-time values so rules are self-contained: when config changes, the rules pack hash changes and jitr asks for reconfirmation.

    {{cfg.<key>}}        this module's config (loom.toml's [module.<name>] overrides module.toml's [config])
    {{gate_fields}}     the fields all enabled gates require humans to fill (including decided_by)
    {{rule_titles}}     the list of all enabled rules (- `name`: title), generated from rule files, so it can't drift
    {{include:<path>}}  inline a file under this module's rules/ (shared script snippets)
    Filters: |py → Python literal; |alt → regex alternation a|b|c; none → as-is (non-strings written as JSON)
    """
    ctx = {"gate_fields": sorted(gate_field_names(reg)),
           "rule_titles": "\n".join(f"- `{r.stem}`: {rule_title(r)}" for x in reg.enabled for r in x.rules())}
    ctx.update({f"cfg.{k}": v for k, v in reg.module_config(m).items()})
    rules_dir = (m.dir / "rules").resolve()

    def fill(mt):
        key, flt = mt.group(1), mt.group(2)
        if key.startswith("include:"):
            f = (rules_dir / key[8:]).resolve()
            if not f.is_relative_to(rules_dir) or not f.is_file():
                die(f"{path}: can't find {key[8:]} to inline")
            return f.read_text(encoding="utf-8").rstrip("\n")
        if key not in ctx:
            die(f"{path}: unknown placeholder {{{{{key}}}}} (available: {', '.join(sorted(ctx))})")
        v = ctx[key]
        if flt == "py":
            return repr(v)
        if flt == "alt":
            return "|".join(re.escape(x) for x in v)
        if flt:
            die(f"{path}: unknown filter |{flt} (available: py, alt)")
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

    return RULE_SLOT.sub(fill, path.read_text(encoding="utf-8"))


def rules_pack(reg: Registry) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for m in reg.enabled:
        for r in m.rules():
            key = f"{RULES_PACK}/units/{r.name}"
            if key in out:
                die(f"rule name conflict: {r.name} (module {m.name})")
            out[key] = render_rule(reg, m, r).encode()
    if out:
        out[f"{RULES_PACK}/pack.yaml"] = (
            f"# {GENERATED_HEADER}\nname: loom\nversion: {loom_version()}\n"
            "description: Loom's process rules — remind or stop at the moment a boundary is crossed, instead of asking you to read the manual first\n").encode()
    return out


def build_agents_md(reg: Registry) -> str:
    root = reg.root
    parts = [f"<!-- {GENERATED_HEADER}. General rules come from .loom/; project rules go in project/AGENTS.project.md, then run ./loom sync -->\n",
             (LOOM_DIR / "core" / "AGENTS.base.md").read_text(encoding="utf-8").rstrip(), "",
             "## Enabled capability modules", "",
             "The following capabilities are provided by modules in `.loom/` and project extensions in `project/extensions/`. Run `./loom modules` to see all available modules.", ""]
    for m in reg.enabled:
        parts.append(f"### {m.name} — {m.summary}")
        lines = []
        kinds = [f"{k['prefix']} ({k['name']})" for k in m.data.get("kinds", [])]
        if kinds:
            lines.append("- Deliverables: " + ", ".join(kinds))
        if m.agents():
            lines.append("- Roles (`./loom role <name>`): " + ", ".join(f"`loom-{p.stem}`" for p in m.agents()))
        if m.skills():
            lines.append("- Guides (`./loom guide <name>`): " + ", ".join(f"`{flow_name(p.name)}`" for p in m.skills()))
        if m.rules():
            lines.append(f"- Rules: {len(m.rules())}, delivered automatically by jitr at the relevant moments (`.jitr/loom/`)")
        for g in m.data.get("gates", []):
            lines.append(f"- **{g.get('name', g['id'])}** (human gate): {g['kind']} `{g['from']} → {'/'.join(g['to'])}` — {g['question']}")
        for c in (c for c in m.data.get("commands", []) if not c.get("hidden")):
            lines.append(f"- Command `./loom {c['name']}`: {c.get('description', '')}")
        for h in m.data.get("hooks", []):
            lines.append(f"- Hook `{h['on']}`: {h.get('description', '')}")
        parts += lines
        snippet = m.dir / "AGENTS.snippet.md"
        if snippet.is_file():
            parts += ["", snippet.read_text(encoding="utf-8").strip()]
        parts.append("")
    proj = root / "project" / "AGENTS.project.md"
    if proj.is_file():
        parts += ["## Project rules (from project/AGENTS.project.md)", "", proj.read_text(encoding="utf-8").strip(), ""]
    return "\n".join(parts)


def desired_outputs(reg: Registry) -> dict[str, bytes]:
    """Harness-independent generated files (AGENTS.md, ./loom, rules pack), plus the translations of the adapters chosen in loom.toml harnesses."""
    out: dict[str, bytes] = {
        "AGENTS.md": build_agents_md(reg).encode(),
        "loom": WRAPPER.format(header=GENERATED_HEADER).encode(),
    }
    out.update(rules_pack(reg))
    for path, data in harness_outputs(reg).items():
        if path in out:
            die(f"{path}, which the adapter wants to generate, conflicts with Loom's own generated files")
        out[path] = data
    return out


def sync(reg: Registry, dry=False) -> list[str]:
    """Assemble generated files; returns the paths that changed (or would change)."""
    root = reg.root
    lock = load_lock(root)
    want = desired_outputs(reg)
    changed = []
    for rel_, data in want.items():
        p = root / rel_
        if not p.is_file() or p.read_bytes() != data:
            changed.append(rel_)
            if not dry:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
                if rel_ == "loom":
                    p.chmod(0o755)
    for rel_ in lock.get("generated", []):
        if rel_ not in want and (root / rel_).exists():
            changed.append(f"{rel_} (deleted)")
            if not dry:
                (root / rel_).unlink()
                d = (root / rel_).parent
                while d != root and d.is_dir() and not any(d.iterdir()):
                    d.rmdir()
                    d = d.parent
    enabled = {m.name for m in reg.enabled}
    for m in reg.enabled:
        if "gitignore" in m.data and write_gitignore_block(root, m.name, m.data["gitignore"], dry):
            changed.append(f".gitignore (loom:{m.name})")
    gi = root / ".gitignore"
    for name in re.findall(r"^# >>> loom:(\S+?) \(", gi.read_text(encoding="utf-8") if gi.is_file() else "", flags=re.M):
        if name not in enabled and write_gitignore_block(root, name, None, dry):
            changed.append(f".gitignore (delete loom:{name})")
    if not dry and any(c.startswith(RULES_PACK) for c in changed):
        jitr_refresh(root)
    if not dry:
        lock["version"] = loom_version()
        lock["generated"] = sorted(want)
        lock.setdefault("migrations", sorted(p.stem for p in (LOOM_DIR / "migrations").glob("*.py")))
        save_lock(root, lock)
    return changed


# ---------------------------------------------------------------- jit-rules bridge
def _jitr(root: Path, *args) -> subprocess.CompletedProcess | None:
    exe = shutil.which("jitr")
    return subprocess.run([exe, *args], cwd=root, capture_output=True, text=True) if exe else None


def jitr_profile(root: Path) -> str:
    f = root / ".jitr" / "profile.yaml"
    m = re.search(r"^name:\s*(\S+)", f.read_text(encoding="utf-8"), re.M) if f.is_file() else None
    return m.group(1) if m else ""


def jitr_refresh(root: Path):
    """After the rules pack changes, make jitr reconfirm (jitr only delivers content that was tested and not changed since)."""
    name = jitr_profile(root)
    if not name or not (r := _jitr(root, "pack", "list", "--profile", name, "--json")) or r.returncode:
        return
    if not any(p.get("name") == "loom" for p in json.loads(r.stdout).get("data", [])):
        return
    r = _jitr(root, "pack", "update", "loom", "--profile", name)
    print("  ~ jitr rules pack updated" if r.returncode == 0 else f"  ! jitr pack update loom failed:\n{(r.stderr or r.stdout).strip()}")


def jitr_setup(root: Path):
    """Attach the rules pack to the project's jitr profile: if there is no profile, create and register one."""
    if not shutil.which("jitr"):
        print("  ! jitr isn't installed: process rules won't be delivered automatically (run ./loom setup again after installing)")
        return
    if not (root / RULES_PACK / "pack.yaml").is_file():
        return
    prof = root / ".jitr" / "profile.yaml"
    if not prof.is_file():
        name = slugify(root.name) or "game"
        prof.write_text(f"name: {name}\npacks:\n  - name: core\n    source: builtin\nsettings: {{}}\n", encoding="utf-8")
        print(f"  + .jitr/profile.yaml (jitr profile {name})")
    name = jitr_profile(root)
    r = _jitr(root, "profile", "list", "--json")
    registered = r and r.returncode == 0 and any(
        Path(x.get("path", "")).resolve() == prof.parent.resolve() for x in json.loads(r.stdout).get("data", []))
    if not registered:
        r = _jitr(root, "profile", "register", str(prof.parent))
        if r.returncode:
            print(f"  ! jitr profile register failed: {(r.stderr or r.stdout).strip()}")
            return
    if re.search(r"^\s*- name: loom\s*$", prof.read_text(encoding="utf-8"), re.M):
        jitr_refresh(root)
        return
    r = _jitr(root, "pack", "add", str(root / RULES_PACK), "--profile", name)
    if r.returncode:
        print(f"  ! jitr pack add failed:\n{(r.stderr or r.stdout).strip()}")
        return
    # jitr records absolute paths; change it to "loom" relative to the profile so the repository works on any machine
    abs_src = str((root / RULES_PACK).resolve())
    for f in (prof, prof.parent / "jitr.lock"):
        if f.is_file():
            f.write_text(f.read_text(encoding="utf-8").replace(f"source: {abs_src}", "source: loom"), encoding="utf-8")
    print("  + jitr rules pack loom attached (see it with jitr unit list)")


def read_event() -> dict:
    try:
        ev = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}
    return ev.get("event", ev) if isinstance(ev, dict) else {}


# Fields only humans may fill, beyond gates: decision sign-off, confirmation of team conventions (checked by ./loom finish before merging a branch that changed conventions)
HUMAN_FIELDS = {"decided_by", "convention_by"}


def gate_field_names(reg: Registry) -> set[str]:
    return {f for g in reg.gates for f in g.get("fields", [])} | HUMAN_FIELDS


def guard_main(guards: dict, name: str):
    """Judgments in module commands that rules call: exit code 0 = violation, 1 = fine, 2 = can't tell (jitr delivers anyway, doesn't block)."""
    if name not in guards:
        print(f"unknown judgment: {name} (available: {' '.join(guards)})", file=sys.stderr)
        sys.exit(2)
    try:
        hit = guards[name](read_event())
    except SystemExit as e:
        if isinstance(e.code, int):
            raise
        print(e.code, file=sys.stderr)
        sys.exit(2)
    except Exception as e:  # noqa: BLE001
        print(f"judgment {name} errored: {e!r}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0 if hit else 1)


def cmd_sync(reg: Registry, a):
    changed = sync(reg, dry=a.check)
    if a.check:
        print("generated files are up to date" if not changed else "needs sync:\n  " + "\n  ".join(changed))
        return 1 if changed else 0
    print("\n".join(f"  ~ {c}" for c in changed) if changed else "generated files are up to date")
