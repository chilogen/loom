# Scenario: no role names or deliverable kinds can be found in how harnesses are connected
# Checks: design/posting.md "./loom explains everything itself" — how harnesses are connected holds no Loom knowledge, and adding a module doesn't touch it
# Approved: awaiting human confirmation
python3 - "$LOOM" <<'PY'
import re, sys, tomllib
from pathlib import Path
root = Path(sys.argv[1])
mods = [root / "core", *sorted((root / "modules").iterdir())]
words = {p.stem for m in mods for p in (m / "agents").glob("*.md")}
for m in mods:
    for k in tomllib.loads((m / "module.toml").read_text(encoding="utf-8")).get("kinds", []):
        words |= {k["name"], k["prefix"]}
pat = re.compile(r"\b(" + "|".join(map(re.escape, sorted(words))) + r")\b")
bad = [f"{f.relative_to(root)}:{n}: {line.strip()}"
       for m in mods for f in (m / "harnesses").glob("*.py")
       for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if pat.search(line)]
if bad:
    print("Module content (role names or deliverable kinds) appears in how harnesses are connected; it may only come from ./loom's output:", *bad, sep="\n")
    sys.exit(1)
PY
