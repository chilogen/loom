"""./loom version: which Loom version is installed, which upstream it came from, which modules are enabled."""
from __future__ import annotations

from ..ledger.base import load_lock, loom_version
from ..ledger.registry import Registry


def cmd_version(reg: Registry, a):
    lock = load_lock(reg.root)
    print(f"Loom {loom_version()}")
    if lock.get("source"):
        print(f"upstream {lock['source']} {lock.get('ref', '')} {lock.get('commit', '')}")
    print("Enabled modules: " + ", ".join(f"{m.name}@{m.data.get('version', '?')}" for m in reg.enabled))
