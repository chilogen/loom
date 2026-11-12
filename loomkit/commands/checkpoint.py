"""./loom checkpoint: end-of-session reconciliation. Which deliverables this session wrote is computed from the ledger's git history, not stored separately."""
from __future__ import annotations

from ..ledger.base import git
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline


def cmd_checkpoint(reg: Registry, a):
    reg.ledger.refresh()
    led = reg.ledger
    touched: list[str] = []
    if led.enabled and led.head():
        email = git("config", "user.email", cwd=reg.root, check=False).stdout.strip()
        author = [f"--author={email}"] if email else []
        marks = git("log", "-1", "--format=%H", "--fixed-strings", "--grep=Loom-Event: checkpoint", *author,
                    led.ref, cwd=reg.root, check=False).stdout.strip()
        rng = [f"{marks}..{led.ref}"] if marks else ["--since=12 hours ago", led.ref]
        ids = git("log", *rng, *author, "--reverse", "--format=%(trailers:key=Loom-Id,valueonly)",
                  cwd=reg.root, check=False).stdout.split()          # which deliverables were written: trailers only
        pl = Pipeline(reg)
        for i in dict.fromkeys(ids):
            if d := pl.docs.get(i):
                touched.append(f"  {d.id:<13} [{d.status}] {d.meta.get('title', '')}")
    print("# End-of-session reconciliation\n")
    print("Deliverables written this session:\n" + ("\n".join(touched) if touched else "  (none)") + "\n")
    print("Write the decisions the human made in this conversation back into deliverables one by one (what's said in conversation doesn't count). " + ("" if reg.reconcile else "If you can't tell where something belongs, ask a human."))
    for text in reg.reconcile:                            # where each kind of decision is written back is said by the module's reconcile
        print(text)
    if led.mark("checkpoint"):
        print("\nCheckpoint recorded on the ledger (the next reconciliation counts from here).")
