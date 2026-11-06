# Migration script

File names `NNNN-<description>.py`, run in file-name order; run as `python3 -I <script> <project-root>`; must be idempotent.
Migrations already run are recorded in the project's `loom.lock`.

Example (adding a new section to every thread):

```python
import sys
from pathlib import Path

root = Path(sys.argv[1])
for p in (root / ".ledger" / "pipeline" / "threads").glob("THREAD-*.md"):
    t = p.read_text(encoding="utf-8")
    if "\n## Risks\n" not in t:
        t = t.replace("\n## Open questions\n", "\n## Risks\nnone\n\n## Open questions\n", 1)
        p.write_text(t, encoding="utf-8")
```
