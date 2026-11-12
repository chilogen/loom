"""A module's scaffold/: copied into the project only when the file doesn't exist; the engine never edits project files directly."""
from __future__ import annotations

import shutil
from pathlib import Path

from ..ledger.module import Module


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
