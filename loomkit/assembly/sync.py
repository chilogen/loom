"""Assemble generated files: AGENTS.md, the ./loom wrapper script, the rules pack, each harness adapter's output."""
from __future__ import annotations

import re

from ..ledger.base import CONTEXT_ANCHOR, GENERATED_HEADER, GENERATED_LIST, die, write_gitignore_block
from ..ledger.registry import Registry
from ..ledger.roles import flow_name
from .adapters import harness_outputs
from .rules import RULES_PACK, jitr_refresh, rules_pack


# ---------------------------------------------------------------- sync
# The only code in the project that doesn't follow the lock: find the engine by the lock and run it. It does only this, so it almost never changes.
WRAPPER = """#!/bin/sh
# {header}
# Find the engine by loom.lock and run it. The engine doesn't live in the project: each machine fetches it by the lock once and refetches if lost. The lock is one line:
#   <source> latest  use the newest version in the source (annotated tags starting with v); <source> <version> <commit>; <source> <commit>
root=$(cd "$(dirname "$0")" && pwd -P)
src= a= b=
[ -f "$root/loom.lock" ] && {{ read -r src a b || :; }} < "$root/loom.lock"
if [ -z "$a" ]; then
  echo "loom: $root/loom.lock should be one line: <where the engine comes from> latest | <version> <commit> | <commit>" >&2
  exit 1
fi
case "$src" in .|./*|../*) from="$root/$src" ;; *) from="$src" ;; esac
version= commit=$a
[ -n "$b" ] && version=$a commit=$b
if [ "$a" = latest ] && [ -z "$b" ]; then
  version=$(git -C "$from" tag -l 'v[0-9]*' --sort=-v:refname 2>/dev/null | head -n 1)
  commit=$(git -C "$from" rev-parse -q --verify "refs/tags/$version^{{commit}}" 2>/dev/null)
  if [ -z "$version" ] || [ -z "$commit" ]; then
    echo "loom: $src has no versions yet (tags starting with v), and the lock says use the latest version" >&2
    exit 1
  fi
fi
home="${{XDG_CACHE_HOME:-$HOME/.cache}}/loom"
engine="$home/$commit"
if [ ! -f "$engine/loom.py" ]; then
  tmp="$home/.fetch.$$"
  mkdir -p "$home" && rm -rf "$tmp"
  if git clone -q --no-checkout "$from" "$tmp" 2>/dev/null && git -C "$tmp" checkout -q "$commit" 2>/dev/null; then
    if [ -n "$version" ] && [ "$(git -C "$tmp" rev-parse -q --verify "refs/tags/$version^{{commit}}")" != "$commit" ]; then
      rm -rf "$tmp"
      echo "loom: version $version in $src isn't the commit $commit in the lock: upstream moved this version elsewhere. The engine wasn't fetched (see loom.lock)" >&2
      exit 1
    fi
    rm -rf "$tmp/.git"
    [ -d "$engine" ] || mv "$tmp" "$engine"
    rm -rf "$tmp"
  else
    rm -rf "$tmp"
    echo "loom: can't fetch the engine: ${{version:+version $version, }}commit $commit of $src (see loom.lock). Can this machine reach that source?" >&2
    exit 1
  fi
fi
export LOOM_ENGINE="$engine" LOOM_VERSION="$version" LOOM_COMMIT="$commit"
exec python3 "$engine/loom.py" --root "$root" "$@"
"""


WRAPPER_FILE = "loom"


def wrapper() -> bytes:
    return WRAPPER.format(header=GENERATED_HEADER).encode()


def _include_in_agents_md(reg: Registry, m) -> bool:
    """Whether an enabled module appears in AGENTS.md: explicit agents_md=true/false wins; otherwise pure jitr-rule modules stay out so local rule thresholds don't leak globally."""
    if "agents_md" in m.data:
        val = m.data["agents_md"]
        if not isinstance(val, bool):
            die(f"{m.dir / 'module.toml'}: agents_md must be true or false (got {val!r})")
        return val
    has_surface = bool(
        m.data.get("kinds")
        or m.agents()
        or m.skills()
        or any(g["module"] == m.name for g in reg.gates)
        or any(not c.get("hidden") for c in m.data.get("commands", []))
        or m.data.get("hooks")
        or (m.dir / "AGENTS.base.md").is_file()
        or (m.dir / "AGENTS.snippet.md").is_file()
    )
    return has_surface or not m.rules()


def build_agents_md(reg: Registry) -> str:
    root = reg.root
    bases = [m for m in reg.enabled if (m.dir / "AGENTS.base.md").is_file()]
    bases = [m for m in bases if m.origin != "core"] or bases   # core's introduction only when no other module gives one
    intro = "\n\n".join((m.dir / "AGENTS.base.md").read_text(encoding="utf-8").strip() for m in bases)  # a later module's continues the earlier one's, as roles do
    parts = [f"<!-- {GENERATED_HEADER}. General rules come from enabled modules; project rules go in project/AGENTS.project.md, then run ./loom sync -->\n",
             intro, "",
             "## Enabled capability modules", "",
             "The following capabilities are provided by enabled modules and project extensions in `project/extensions/`. Run `./loom modules` to see all available modules.", ""]
    for m in reg.enabled:
        if not _include_in_agents_md(reg, m):
            continue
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
        for g in (g for g in reg.gates if g["module"] == m.name):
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
    parts += [reg.activation.scenario_guidance(), ""]
    proj = root / "project" / "AGENTS.project.md"
    if proj.is_file():
        parts += ["## Project rules (from project/AGENTS.project.md)", "", proj.read_text(encoding="utf-8").strip(), ""]
    return "\n".join(parts)


def desired_outputs(reg: Registry) -> dict[str, bytes]:
    """Harness-independent generated files (AGENTS.md, ./loom, rules pack), plus the translations of the adapters chosen in loom.toml harnesses."""
    out: dict[str, bytes] = {
        "AGENTS.md": build_agents_md(reg).encode(),
        WRAPPER_FILE: wrapper(),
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
    for kind in reg.kinds:                       # context is the part modules answer: a section taking its anchor would be read in its place
        if CONTEXT_ANCHOR in reg.owned(kind) | reg.owned(kind, work=True):
            die(f"{reg.template(kind)}: @{CONTEXT_ANCHOR} is reserved for what modules answer at the context moment (./loom show <ID> {CONTEXT_ANCHOR}); give the section another anchor")
    want = desired_outputs(reg)
    listed = root / GENERATED_LIST
    before = listed.read_text(encoding="utf-8").split("\n") if listed.is_file() else []
    changed = []
    for rel_, data in want.items():
        p = root / rel_
        if not p.is_file() or p.read_bytes() != data:
            changed.append(rel_)
            if not dry:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
                if rel_ == WRAPPER_FILE:
                    p.chmod(0o755)
    for rel_ in filter(None, before):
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
    now = "\n".join(sorted(want)) + "\n"
    if now != "\n".join(before):
        changed.append(GENERATED_LIST)
        if not dry:
            listed.write_text(now, encoding="utf-8")
    return changed
