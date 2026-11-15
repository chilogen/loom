"""./loom checkpoint: end-of-session reconciliation, read-only. Which deliverables this session wrote is computed from the Loom-Session on ledger commits; nothing is written to the ledger."""
from __future__ import annotations

from ..ledger.base import git
from ..ledger.branch import posting_source
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline


def written_this_session(reg: Registry) -> list[str]:
    """IDs written in this session, matching harness/session when the harness is known;
    with no session known, this author's commits of the last 12 hours."""
    led = reg.ledger
    if not (led.enabled and led.head()):
        return []
    source = posting_source()
    if session := source.get("session"):
        harness = source["harness"]
        log = git("log", "--reverse", "--format=%(trailers:key=Loom-Session,valueonly,separator=%x1f)%x1d"
                  "%(trailers:key=Loom-Harness,valueonly,separator=%x1f)%x1d%(trailers:key=Loom-Id,valueonly,separator=%x1f)%x1e",
                  led.ref, cwd=reg.root, check=False).stdout
        ids = []
        for rec in log.split("\x1e"):
            if not rec.strip("\n"):
                continue
            sessions, recorded_harnesses, written = rec.strip("\n").split("\x1d")
            if session in sessions.split("\x1f") and (harness == "unknown" or harness in recorded_harnesses.split("\x1f")):
                ids += [i for i in written.split("\x1f") if i]
        return ids
    email = git("config", "user.email", cwd=reg.root, check=False).stdout.strip()
    author = [f"--author={email}"] if email else []
    return git("log", "--since=12 hours ago", *author, "--reverse", "--format=%(trailers:key=Loom-Id,valueonly)",
               led.ref, cwd=reg.root, check=False).stdout.split()


def cmd_checkpoint(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    touched = [f"  {d.id:<13} [{d.status}] {d.meta.get('title', '')}"
               for i in dict.fromkeys(written_this_session(reg)) if (d := pl.docs.get(i))]
    print("# End-of-session reconciliation\n")
    print("Deliverables written this session:\n" + ("\n".join(touched) if touched else "  (none)") + "\n")
    print("Write the decisions the human made in this conversation back into the deliverables named in it (what's said in conversation doesn't count): "
          "one command per deliverable per turn, all of that turn's entries in it. Write only to a deliverable someone named, never one guessed from the content; "
          "with no named target, write nothing. Something that looks new may be offered to the human as a new deliverable; create it only when they ask."
          + ("" if reg.reconcile else " If you can't tell where something belongs, ask a human."))
    for text in reg.reconcile:                            # where each kind of decision is written back is said by the module's reconcile
        print(text)
