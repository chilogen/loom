"""./loom sync: assemble generated files, or only check that they are up to date."""
from __future__ import annotations

from ..ledger.registry import Registry
from ..assembly.sync import sync


def cmd_sync(reg: Registry, a):
    changed = sync(reg, dry=a.check)
    if a.check:
        print("generated files are up to date" if not changed else "needs sync:\n  " + "\n  ".join(changed))
        return 1 if changed else 0
    print("\n".join(f"  ~ {c}" for c in changed) if changed else "generated files are up to date")
