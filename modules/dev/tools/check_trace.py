"""requirement:building hook: before building, the Agent has traced the existing files the requirement touches.
It's the Agent's good-faith step, not a human gate: "Trace" holds real content and traced is exactly yes. Refusals say which commands finish it."""
import os
import sys

import loom

reg = loom.project()
doc = loom.Pipeline(reg).get(os.environ["LOOM_ID"])
missing = []
if not loom.has_content(doc.section("@trace")):
    missing.append(f"write what tracing the touched files found: ./loom trace <paths>, then ./loom write {doc.id} trace")
if str(doc.meta.get("traced") or "").strip() != "yes":
    missing.append(f"mark the trace done: ./loom set {doc.id} traced=yes")
if missing:
    sys.exit(f"{doc.id} hasn't traced the existing files it touches (./loom trace <paths>): " + "; ".join(missing))
