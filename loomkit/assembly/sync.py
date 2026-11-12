"""Assemble generated files: AGENTS.md, the ./loom wrapper script, the rules pack, each harness adapter's output."""
from __future__ import annotations

import re

from ..ledger.base import GENERATED_HEADER, LOOM_DIR, die, load_lock, loom_version, save_lock, write_gitignore_block
from ..ledger.registry import Registry
from ..ledger.roles import flow_name
from .adapters import harness_outputs
from .rules import RULES_PACK, jitr_refresh, rules_pack


# ---------------------------------------------------------------- sync
WRAPPER = """#!/bin/sh
# {header}
exec python3 "$(dirname "$0")/.loom/loom.py" "$@"
"""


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
