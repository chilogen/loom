# Scenario: no role names or deliverable kinds can be found in how harnesses are connected
# Checks: design/posting.md "./loom explains everything itself" — how harnesses are connected holds no Loom knowledge, and adding a module doesn't touch it
# Approved: awaiting human confirmation
from lib import *
import re, tomllib

mods = [LOOM / "core", *sorted((LOOM / "modules").iterdir())]
words = {p.stem for m in mods for p in (m / "agents").glob("*.md")}
for m in mods:
    for k in tomllib.loads((m / "module.toml").read_text()).get("kinds", []):
        words |= {k["name"], k["prefix"]}
pat = re.compile(r"\b(" + "|".join(map(re.escape, sorted(words))) + r")\b")
bad = [
    f"{f.relative_to(LOOM)}:{n}: {line.strip()}"
    for m in mods
    for f in (m / "harnesses").glob("*.py")
    for n, line in enumerate(f.read_text().splitlines(), 1)
    if pat.search(line)
]
if bad:
    fail("\n".join(bad))
