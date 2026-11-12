"""./loom checkpoint: end-of-session reconciliation. Which deliverables this session wrote is computed from the ledger's git history, not stored separately."""
from __future__ import annotations

import os

from ..ledger.base import git
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline


def cmd_checkpoint(reg: Registry, a):
    reg.ledger.refresh()                                  # save manual edits first
    led = reg.ledger
    touched: list[str] = []
    if led.enabled and (led.path / ".git").exists():
        email = git("config", "user.email", cwd=reg.root, check=False).stdout.strip()
        marks = git("log", "-1", "--format=%H", "--fixed-strings", "--grep=[loom] checkpoint",
                    *([f"--author={email}"] if email else []), cwd=led.path, check=False).stdout.strip()
        rng = [f"{marks}..HEAD"] if marks else ["--since=12 hours ago"]
        files = git("log", *rng, *([f"--author={email}"] if email else []), "--name-only", "--format=",
                    cwd=led.path, check=False).stdout.split()
        pl = Pipeline(reg)
        by_path = {pl.rel(d.path): d for d in pl.docs.values()}
        for f in dict.fromkeys(files):
            d = by_path.get(os.path.relpath(led.path / f, reg.root))
            if d:
                touched.append(f"  {d.id:<13} [{d.status}] {d.meta.get('title', '')}")
    print("# End-of-session reconciliation\n")
    print("Deliverables written this session:\n" + ("\n".join(touched) if touched else "  (none)") + "\n")
    print("Write the decisions the human made in this conversation back into deliverables one by one (what's said in conversation doesn't count). " + ("" if reg.reconcile else "If you can't tell where something belongs, ask a human."))
    for text in reg.reconcile:                            # where each kind of decision is written back is said by the module's reconcile
        print(text)
    if led.mark("checkpoint"):
        print("\nCheckpoint recorded on the ledger (the next reconciliation counts from here).")
