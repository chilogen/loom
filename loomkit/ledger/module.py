"""Modules: what a module is and where it's discovered (core, upstream modules, project extensions)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("Loom needs Python 3.11+ (it uses the standard library's tomllib)")

from .base import LOOM_DIR, die


@dataclass
class Module:
    name: str
    dir: Path
    origin: str  # core | upstream | extension
    data: dict

    @property
    def summary(self) -> str:
        return self.data.get("summary", "")

    def agents(self) -> list[Path]:
        d = self.dir / "agents"
        return sorted(d.glob("*.md")) if d.is_dir() else []

    def rules(self) -> list[Path]:
        d = self.dir / "rules"
        return sorted(d.glob("*.md")) if d.is_dir() else []

    def skills(self) -> list[Path]:
        d = self.dir / "skills"
        return sorted(p for p in d.iterdir() if (p / "SKILL.md").is_file()) if d.is_dir() else []


def read_module(d: Path, origin: str) -> Module | None:
    f = d / "module.toml"
    if not f.is_file():
        return None
    data = tomllib.loads(f.read_text(encoding="utf-8"))
    name = data.get("name") or d.name
    if name != d.name:
        die(f"{f}: name={name!r} doesn't match the directory name {d.name!r}")
    return Module(name, d, origin, data)


def available_modules(root: Path) -> dict[str, Module]:
    mods: dict[str, Module] = {}
    core = read_module(LOOM_DIR / "core", "core")
    if core:
        mods["core"] = core
    for base, origin in ((LOOM_DIR / "modules", "upstream"), (root / "project" / "extensions", "extension")):
        if base.is_dir():
            for d in sorted(base.iterdir()):
                m = read_module(d, origin) if d.is_dir() else None
                if m:
                    if m.name in mods:
                        die(f"module name conflict: {m.name} ({mods[m.name].dir} and {m.dir})")
                    mods[m.name] = m
    return mods
