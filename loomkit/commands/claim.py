"""./loom claim: claim a deliverable."""
from __future__ import annotations

from ..ledger.registry import Registry
from ..ledger.claim import claim


# ---------------------------------------------------------------- claim
def cmd_claim(reg: Registry, a):
    reg.ledger.write(lambda: claim(reg, a), "claim", a.id, f"claim {a.as_}")
