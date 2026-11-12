"""./loom setup: prepare the local environment — ledger, generated files, rules pack, each module's setup hook."""
from __future__ import annotations

from ..ledger.registry import Registry
from ..assembly.rules import jitr_setup
from ..assembly.sync import sync


def cmd_setup(reg: Registry, a):
    if reg.ledger.enabled:
        reg.ledger.ensure()
    elif reg.config.get("ledger", {}).get("ref") or reg.config.get("ledger", {}).get("branch"):
        print("Not a git repository: the shared ledger isn't enabled, and deliverables will be written directly in pipeline/ in the workspace")
    sync(reg)
    jitr_setup(reg.root)
    fails = reg.run_hooks("setup")
    for f in fails:
        print("FAIL " + f)
    print("Environment ready" if not fails else "Some setup hooks failed, see above")
    return 1 if fails else 0
