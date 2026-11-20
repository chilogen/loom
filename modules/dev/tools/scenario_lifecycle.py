"""Refuse landing while an approved scenario reference still names a draft artifact."""
import os
import re
import sys
from pathlib import Path

import loom


reg = loom.project()
contract = reg.capability("scenario")
if contract.get("mode") == "ledger-only":
    raise SystemExit(0)

doc = loom.Pipeline(reg).get(os.environ["LOOM_ID"])
draft = Path(str(contract["draft"]))
references = []
for line in doc.section("@scenarios").splitlines():
    match = re.match(r"^\s*-\s+([^:\s]+)\s*:", line)
    if match:
        references.append(match.group(1))

remaining = [name for name in references if (reg.root / draft / name).is_file()]
if remaining:
    names = ", ".join(remaining)
    sys.exit(f"listed scenario {names} remains in draft path {draft}; move it according to the scenario provider contract")
