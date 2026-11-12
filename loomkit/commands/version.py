"""./loom version: which engine version is in use and which modules are enabled."""
from __future__ import annotations

from ..ledger.base import LOOM_DIR, loom_version, read_lock
from ..ledger.registry import Registry


def cmd_version(reg: Registry, a):
    source, commit = read_lock(reg.root)
    print(f"Loom {loom_version()}")
    print(f"engine {source} {commit} ({LOOM_DIR})" if commit else f"engine {LOOM_DIR} (no lock here)")
    print("Enabled modules: " + ", ".join(f"{m.name}@{m.data.get('version', '?')}" for m in reg.enabled))
