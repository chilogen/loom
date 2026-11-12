"""./loom version: which engine version is in use and which modules are enabled."""
from __future__ import annotations

from ..ledger.base import LATEST, LOOM_DIR, engine_identity, loom_version, read_lock
from ..ledger.registry import Registry


def cmd_version(reg: Registry, a):
    source, version, commit = read_lock(reg.root)
    _, running = engine_identity()
    print(f"Loom {loom_version()}")
    if not source:
        print(f"engine {LOOM_DIR} (no lock here)")
    elif version == LATEST:
        print(f"engine {source} latest version {loom_version()} {running} ({LOOM_DIR})")
    else:
        print(f"engine {source} {version + ' ' if version else ''}{commit} ({LOOM_DIR})")
    print("Enabled modules: " + ", ".join(m.name for m in reg.enabled))   # upstream modules follow the engine version; no separate version reported
