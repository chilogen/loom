"""build:feedback hook: in a build's ## Playtest log, every session (### subheading) must answer every PQ."""
import os
import re
import sys
from pathlib import Path

import loom

pl = loom.Pipeline(loom.Registry(Path(os.environ["LOOM_ROOT"])))
build = pl.get(os.environ["LOOM_ID"])
pqs = list(dict.fromkeys(re.findall(r"\bPQ-\d+\b", loom.strip_comments(build.section("@focus")))))
records = loom.strip_comments(build.section("@sessions"))
sessions = re.split(r"^###\s+", records, flags=re.M)[1:]
if not sessions:
    sys.exit("## Playtest log has no playtest sessions yet (one ### subheading per session)")
missing = []
for s in sessions:
    title = s.splitlines()[0].strip()
    if lack := [pq for pq in pqs if not re.search(rf"\b{pq}\b", s)]:
        missing.append(f"{title}: {', '.join(lack)}")
if missing:
    sys.exit("these playtests didn't answer every playtest focus (if not observed, write 'not observed'):\n  " + "\n  ".join(missing))
