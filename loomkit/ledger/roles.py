"""Roles and guides: the only sources are agents/*.md (roles) and skills/<name>/ (guides) in modules, independent of any specific harness.

Any harness that can run a shell and read AGENTS.md gets all the content with `./loom role <name>` and `./loom guide [name]`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .base import die
from .document import split_front


@dataclass
class Role:
    name: str            # loom-developer: the same name in every harness
    description: str
    body: str            # the body with frontmatter removed
    text: str            # original text (frontmatter name already changed to name)
    module: str
    model: str = "balanced"    # default model tier (frontmatter model); projects change it in loom.toml [roles.<role>]
    interactive: bool = False  # needs live interaction with a human (frontmatter interactive): done in the human's own conversation, not handed to another session
    session: str = ""          # fresh requires a separate conversation with no inherited history


@dataclass
class Flow:
    name: str            # loom (the entry), loom-extend, loom-playtest-prep…
    description: str
    body: str
    text: str
    files: dict          # files in the guide directory other than SKILL.md: relative path → bytes
    module: str


ENTRY = "loom"           # the entry guide: core gives the half that holds for any practice, and the practice's module continues it with skills/loom/ of the same name


def flow_name(name: str) -> str:
    """Guides (skills) all get the loom- prefix; the entry guide named loom stays loom."""
    return name if name == "loom" else f"loom-{name}"


def _front(text: str) -> tuple[dict, str]:
    fm, body = split_front(text)
    meta = dict(re.match(r"^(\w+):\s*(.*)$", l).groups() for l in fm or [] if re.match(r"^\w+:", l))
    return meta, body.lstrip("\n")


LOOM_KEYS = ("model", "interactive", "session")     # keys in role frontmatter only for ./loom: not written into each harness's generated files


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
            text = p.read_text(encoding="utf-8")
            meta, body = _front(text)
            if name in out:                       # a later module's role of the same name continues the earlier one, whose frontmatter holds
                r = out[name]
                r.body = f"{r.body.rstrip()}\n\n{body}"
                fm, _ = split_front(r.text)
                r.text = r.body if fm is None else "---\n" + "".join(l + "\n" for l in fm) + "---\n" + r.body
                continue
            interactive = meta.get("interactive", "").strip() == "true"
            session = meta.get("session", "").strip()
            if session and (session != "fresh" or interactive):
                die(f"{p}: session may only be fresh, and only on a non-interactive role")
            out[name] = Role(name, meta.get("description", ""), body, _rename(text, name), m.name,
                             meta.get("model", "").strip() or "balanced", interactive, session)
    if "loom-developer" in out:
        role = out["loom-developer"]
        role.body = f"{role.body.rstrip()}\n\n{reg.activation.scenario_guidance()}\n"
        fm, _ = split_front(role.text)
        role.text = role.body if fm is None else "---\n" + "".join(l + "\n" for l in fm) + "---\n" + role.body
    return list(out.values())


def flows(reg) -> list[Flow]:
    out: dict[str, Flow] = {}
    for m in reg.enabled:
        for d in m.skills():
            name = flow_name(d.name)
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            meta, body = _front(text)
            files = {str(f.relative_to(d)): f.read_bytes() for f in sorted(d.rglob("*"))
                     if f.is_file() and f.name != "SKILL.md"}
            if name == ENTRY and name in out:         # the entry guide: the practice's module continues after the general half
                o = out[name]
                o.description = f"{o.description.rstrip('.')}. {meta.get('description', '')}"
                o.body = f"{o.body.rstrip()}\n\n{body}"
                o.text = f"---\nname: {name}\ndescription: {o.description}\n---\n{o.body}"
                o.files.update(files)
                continue
            if name in out:
                die(f"guide name conflict: {d.name} (module {m.name})")
            out[name] = Flow(name, meta.get("description", ""), body, _rename(text, name), files, m.name)
    if ENTRY in out:
        flow = out[ENTRY]
        flow.body = f"{flow.body.rstrip()}\n\n{reg.activation.scenario_guidance()}\n"
        fm, _ = split_front(flow.text)
        flow.text = flow.body if fm is None else "---\n" + "".join(l + "\n" for l in fm) + "---\n" + flow.body
    return list(out.values())


def pick(items: list, name: str, what: str, cmd: str):
    for x in items:
        if name in (x.name, x.name.removeprefix("loom-")):
            return x
    die(f"no {what} {name!r}. Available: {'  '.join(x.name for x in items)} (./loom {cmd})")
