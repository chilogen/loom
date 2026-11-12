"""./loom ledger: view and sync the shared ledger (init / sync / status / path)."""
from __future__ import annotations

from ..ledger.base import die, git
from ..ledger.registry import Registry


def cmd_ledger(reg: Registry, a):
    L = reg.ledger
    if not L.enabled:
        die("the shared ledger isn't enabled ([ledger] branch in loom.toml is empty, or this isn't a git repository)")
    if a.action == "path":
        print(L.path)
    elif a.action == "init":
        L.ensure()
    elif a.action == "sync":
        L.refresh()
        print("Ledger synced")
    elif a.action == "status":
        L.ensure()
        print(git("status", "--short", "--branch", cwd=L.path).stdout.rstrip())
        print(git("log", "--oneline", "-10", cwd=L.path).stdout.rstrip())
