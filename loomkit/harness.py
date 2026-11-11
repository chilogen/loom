"""Independent of any specific harness: roles and guides come from commands (./loom role / guide); each harness's format is translated by a pluggable adapter.

The only sources of content are agents/*.md (roles) and skills/<name>/ (guides) in modules. Any harness that can run a shell and read AGENTS.md
gets all the content with `./loom role <name>` and `./loom guide [name]`; adapters only translate the same content into some harness's
native format (Claude Code's .claude/agents, .claude/skills). Hook-type capabilities all go to jitr, not adapters.

Adapters are harnesses/<name>.py in modules, selected by harnesses = [...] in loom.toml, by convention:
    DETECT = ["CLAUDECODE"]          # optional: these environment variables present = running inside this harness (ledger commits record the harness from this)
    SESSION = "CLAUDE_CODE_SESSION_ID"   # optional: which environment variable holds the current session's ID (ledger commits record it, used to find the original conversation when tracing back)
    def outputs(roles, flows) -> dict[str, bytes]   # path relative to the project root → content, written and managed by ./loom sync
"""
from __future__ import annotations

import importlib.util
import re
from dataclasses import dataclass
from pathlib import Path

from .base import *  # noqa: F401,F403
from .document import split_front


@dataclass
class Role:
    name: str            # loom-planner: the same name in every harness
    description: str
    body: str            # the body with frontmatter removed
    text: str            # original text (frontmatter name already changed to name)
    module: str
    model: str = "balanced"    # default model tier (frontmatter model); projects change it in loom.toml [roles.<role>]
    interactive: bool = False  # needs live interaction with a human (frontmatter interactive): the driver doesn't dispatch it


@dataclass
class Flow:
    name: str            # loom (the entry), loom-extend, loom-playtest-prep…
    description: str
    body: str
    text: str
    files: dict          # files in the guide directory other than SKILL.md: relative path → bytes
    module: str


def flow_name(name: str) -> str:
    """Guides (skills) all get the loom- prefix; the entry guide named loom stays loom."""
    return name if name == "loom" else f"loom-{name}"


def _front(text: str) -> tuple[dict, str]:
    fm, body = split_front(text)
    meta = dict(re.match(r"^(\w+):\s*(.*)$", l).groups() for l in fm or [] if re.match(r"^\w+:", l))
    return meta, body.lstrip("\n")


LOOM_KEYS = ("model", "interactive")     # keys in role frontmatter only for ./loom: not written into each harness's generated files


def _rename(text: str, name: str) -> str:
    fm, body = split_front(text)
    if fm is not None:
        text = "---\n" + "".join(l + "\n" for l in fm if l.split(":", 1)[0].strip() not in LOOM_KEYS) + "---\n" + body
    return re.sub(r"^name:\s*\S+", f"name: {name}", text, count=1, flags=re.M)


def roles(reg) -> list[Role]:
    out: dict[str, Role] = {}
    for m in reg.enabled:
        for p in m.agents():
            name = f"loom-{p.stem}"
            if name in out:
                die(f"role name conflict: {p.stem} (module {m.name})")
            text = p.read_text(encoding="utf-8")
            meta, body = _front(text)
            out[name] = Role(name, meta.get("description", ""), body, _rename(text, name), m.name,
                             meta.get("model", "").strip() or "balanced", meta.get("interactive", "").strip() == "true")
    return list(out.values())


def flows(reg) -> list[Flow]:
    out: dict[str, Flow] = {}
    for m in reg.enabled:
        for d in m.skills():
            name = flow_name(d.name)
            if name in out:
                die(f"guide name conflict: {d.name} (module {m.name})")
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            meta, body = _front(text)
            files = {str(f.relative_to(d)): f.read_bytes() for f in sorted(d.rglob("*"))
                     if f.is_file() and f.name != "SKILL.md"}
            out[name] = Flow(name, meta.get("description", ""), body, _rename(text, name), files, m.name)
    return list(out.values())


def _pick(items: list, name: str, what: str, cmd: str):
    for x in items:
        if name in (x.name, x.name.removeprefix("loom-")):
            return x
    die(f"no {what} {name!r}. Available: {'  '.join(x.name for x in items)} (./loom {cmd})")


def cmd_role(reg, a):
    rs = roles(reg)
    if not a.name:
        for r in rs:
            print(f"  {r.name:<24} {r.description}")
        print("\n./loom role <name> outputs the role description. Handing to a role = opening a new Agent session with only the role description and ID.")
        return
    r = _pick(rs, a.name, "role", "role")
    print(f"# Role {r.name}\n\n> {r.description}\n\n{r.body.rstrip()}")


def cmd_guide(reg, a):
    fs = flows(reg)
    if a.list:
        for x in fs:
            print(f"  {x.name:<24} {x.description[:70]}")
        print("\n./loom guide [name] outputs a guide; without a name, the entry guide loom.")
        return
    f = _pick(fs, a.name or "loom", "guide", "guide --list")
    if a.file:
        if a.file not in f.files:
            die(f"{f.name} has no attached file {a.file!r}; it has: {'  '.join(f.files) or 'none'}")
        print(f.files[a.file].decode("utf-8").rstrip())
        return
    print(f"# Guide {f.name}\n\n> {f.description}\n\n{f.body.rstrip()}")
    if f.files:
        print(f"\nAttached files (./loom guide {f.name} <file>): " + "  ".join(f.files))


# ---------------------------------------------------------------- adapters
def adapter_files(*dirs: Path) -> dict[str, Path]:
    """Find harnesses/*.py under these module directories (or directories containing modules)."""
    out: dict[str, Path] = {}
    for d in dirs:
        for f in sorted(d.glob("harnesses/*.py")) + sorted(d.glob("*/harnesses/*.py")) + sorted(d.glob("*/*/harnesses/*.py")):
            out.setdefault(f.stem, f)
    return out


def load_adapter(f: Path):
    spec = importlib.util.spec_from_file_location(f"loom_harness_{f.stem}", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def harness_outputs(reg) -> dict[str, bytes]:
    found = adapter_files(*(m.dir for m in reg.enabled))
    out: dict[str, bytes] = {}
    names = reg.config.get("harnesses", [])
    for name in names:
        if name not in found:
            die(f"{name!r} in loom.toml harnesses has no adapter; available: {' '.join(found) or 'none'}"
                "(harnesses not in the list read AGENTS.md directly and get content with ./loom role / guide)")
        rs, fs = roles(reg), flows(reg)
        for path, data in load_adapter(found[name]).outputs(rs, fs).items():
            if path in out:
                die(f"adapter {name} and another adapter both want to generate {path}")
            out[path] = data
    return out
