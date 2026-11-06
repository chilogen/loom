"""check hook: asset files exist; AI-generated assets have a generation record; external assets have a license."""
import os
import sys
from pathlib import Path

import loom

root = Path(os.environ["LOOM_ROOT"])
pl = loom.Pipeline(loom.Registry(root))
# With release-assets enabled, asset files may not have been pulled locally yet: being in the manifest counts as existing
manifest = root / "assets.manifest"
listed = {l.split(" ", 2)[2] for l in manifest.read_text(encoding="utf-8").splitlines()
          if l and not l.startswith("#")} if manifest.is_file() else set()
errs = []
for d in pl.of("asset"):
    if d.status in ("rejected", "replaced", "requested"):
        continue
    for f in d.lst("files"):
        if not (root / f).exists() and f not in listed:
            errs.append(f"{d.id}: file doesn't exist {f}")
    src = d.meta.get("source")
    if src == "ai-generated" and not loom.strip_comments(d.section("@generation")):
        errs.append(f"{d.id}: AI-generated asset missing ## Generation record")
    if src in ("licensed", "purchased") and not d.meta.get("license"):
        errs.append(f"{d.id}: external asset missing license")
if errs:
    sys.exit("\n".join(errs))
