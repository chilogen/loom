"""./loom ledger: the shared ledger (init / sync / status / path / snapshot)."""
from __future__ import annotations

from ..ledger.base import die, git
from ..ledger.registry import Registry
from ..ledger.work import sync_work


def cmd_ledger(reg: Registry, a):
    L = reg.ledger
    if not L.enabled:
        die("the shared ledger isn't enabled ([ledger] ref in loom.toml is empty, or this isn't a git repository)")
    if a.action == "path":
        print(L.snapshot)
    elif a.action == "init":
        L.ensure()
    elif a.action == "sync":
        L.refresh()
        if not L.push:
            print("Ledger not synced: [ledger] push = false in loom.toml, so this machine's ledger writes stay here "
                  "and the remote's later writes aren't fetched (only a ledger missing here is fetched)")
        else:
            sync_work(reg)
            print("Ledger synced")
    elif a.action == "snapshot":
        L.ensure(quiet=True)
        L.drop_snapshot()
        L.export()
        print(f"snapshot re-exported: {L.snapshot} (from {L.head()[:12]})")
    elif a.action == "status":
        L.ensure(quiet=True)
        print(f"ledger {L.ref} @ {L.head()[:12]}  snapshot {L.snapshot}")
        print(git("log", "--oneline", "-10", L.ref, cwd=reg.root).stdout.rstrip())
