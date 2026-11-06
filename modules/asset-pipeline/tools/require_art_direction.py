"""asset:producing hook: the art direction must already be confirmed by a human."""
import os
import sys
from pathlib import Path

import loom

f = Path(os.environ["LOOM_ROOT"]) / "project" / "art-direction.md"
if not f.is_file():
    sys.exit("project/art-direction.md is missing (run loom enable asset-pipeline again to generate the template)")
doc = loom.load_doc(f, "art-direction")
if doc.meta.get("status") != "confirmed" or not doc.meta.get("confirmed_by"):
    sys.exit("project/art-direction.md hasn't been confirmed by a human yet (needs status: confirmed and confirmed_by)")
