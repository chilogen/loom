"""check: production code ([module.prototype] production) doesn't reference the prototypes directory; each file that does is named."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = Path(os.environ["LOOM_ROOT"])
proto = os.environ.get("LOOM_CFG_DIR", "prototypes").strip("/") + "/"
production = json.loads(os.environ.get("LOOM_CFG_PRODUCTION", '["game/", "tools/"]'))
r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z", "--", *production], cwd=root, capture_output=True, text=True)
leaning = []
for name in filter(None, r.stdout.split("\0")):
    try:
        if proto in (root / name).read_text(encoding="utf-8"):
            leaning.append(name)
    except (OSError, UnicodeDecodeError):
        continue
if leaning:
    sys.exit("production code references the prototype (rewrite what carries over to production standards instead):\n"
             + "\n".join(f"  {n}" for n in leaning))
