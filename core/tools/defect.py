"""Conditions on a defect that need computing, hooked on two moments:

  new     about to be posted (new:defect, the --set fields in LOOM_SETS): violates is a deliverable a human has judged, and the judgment holds; repro says how to see it
  fixed   about to enter fixed (defect:fixed): caused_by is a deliverable, or unknown

"Judged" needs no practice word: at least one gate of its kind has all its fields filled, and none of its approvals went stale.
"""
import json
import os
import sys

import loom


def judged(reg, d) -> bool:
    gates = [g for g in reg.gates if g["kind"] == d.kind and g.get("fields")]
    return any(loom.filled(d, g) for g in gates) and loom.outdated(reg, d) is None


def new(pl, sets: dict) -> list[str]:
    out = []
    target = str(sets.get("violates") or "").strip()
    if not str(sets.get("repro") or "").strip():
        out.append("needs --set repro=\"<command → what is seen, what was expected>\"")
    if target and target not in pl.docs:
        out.append(f"violates={target}: no such deliverable")
    elif target and not judged(pl.reg, pl.docs[target]):
        d = pl.docs[target]
        why = "its approval went stale (the basis changed after the judgment; it's being judged again)" if loom.outdated(pl.reg, d) \
            else "no human has judged it"
        out.append(f"violates={target}: {why}. If no human judgment says what the product should do, it isn't a defect: "
                   "open what your practice uses for new wants")
    return out


def fixed(pl, d) -> list[str]:
    cause = str(d.meta.get("caused_by") or "").strip()
    if cause and cause != "unknown" and cause not in pl.docs:
        return [f"caused_by={cause}: no such deliverable; the deliverable that caused it, or unknown"]
    return []


if __name__ == "__main__":
    pl = loom.Pipeline(loom.project())
    if sys.argv[1] == "new":
        problems = new(pl, json.loads(os.environ.get("LOOM_SETS") or "{}"))
    else:
        problems = fixed(pl, pl.get(os.environ["LOOM_ID"]))
    if problems:
        sys.exit("\n".join(problems))
