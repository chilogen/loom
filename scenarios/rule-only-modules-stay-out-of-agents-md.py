# Scenario: a pure jitr-rule module (rules/*.md only) is omitted from global AGENTS.md by default so local numeric thresholds never leak into every session, while its rules still assemble into .jitr/loom/ and ./loom modules still lists it; agents_md = true|false overrides this explicitly, and a non-boolean agents_md is refused
# Checks: REQ-55 Design 1 "Keep pure jitr-rule modules out of global AGENTS.md"
from lib import *

proj = Path(str(GAME) + ".rule-only")
command([sys.executable, LOOM / "loom.py", "init", proj, "--practice", "dev"])
os.chdir(proj)

# 1. Pure jitr-rule extension whose summary and config mention a numeric threshold (450 lines).
hygiene = Path("project/extensions/code-hygiene")
(hygiene / "rules").mkdir(parents=True)
write(
    hygiene / "module.toml",
    """name = "code-hygiene"
version = "0.1.0"
summary = "remind when a source file exceeds 450 lines"
requires = ["core"]

[config]
max_lines = 450
""",
)
write(
    hygiene / "rules/code-hygiene.max-lines.md",
    """---
title: Consider splitting files over 450 lines
trigger:
  events: [tool]
  tools: [write]
  paths: ['src/**']
deliver:
  as: inject
topic: code-hygiene.max-lines
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [src/app.py], content: "x"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [README.md], content: "x"}
---
File exceeds {{cfg.max_lines}} lines; check whether responsibilities are mixed.
""",
)

loom("sync")
agents = Path("AGENTS.md").read_text(encoding="utf-8")
absent(agents, "code-hygiene")
absent(agents, "450")
absent(agents, "Consider splitting files")

unit = Path(".jitr/loom/units/code-hygiene.max-lines.md")
assert unit.is_file(), "pure rule module's unit must still be assembled into .jitr/loom/units/"
contains(unit.read_text(encoding="utf-8"), "File exceeds 450 lines")

mods = loom("modules")
contains(mods, "code-hygiene")
contains(mods, "code-hygiene.max-lines")

# 2. Explicit agents_md = true opts a pure rule module into AGENTS.md (still showing only rule count, never rule title/body).
write(
    hygiene / "module.toml",
    (hygiene / "module.toml").read_text(encoding="utf-8").replace(
        'requires = ["core"]',
        'requires = ["core"]\nagents_md = true',
    ),
)
loom("sync")
agents = Path("AGENTS.md").read_text(encoding="utf-8")
contains(agents, "### code-hygiene")
contains(agents, "Rules: 1")
absent(agents, "Consider splitting files")
absent(agents, "check whether responsibilities are mixed")

# 3. A module with another surface (public command) + rules can explicitly opt out with agents_md = false.
mixed = Path("project/extensions/mixed-cap")
(mixed / "rules").mkdir(parents=True)
(mixed / "tools").mkdir(parents=True)
write(mixed / "tools/ping.py", "print('ok')\n")
write(
    mixed / "module.toml",
    """name = "mixed-cap"
version = "0.1.0"
summary = "local checks with 999 line threshold"
requires = ["core"]
agents_md = false

[[commands]]
name = "mixed-ping"
run = "{python} {module}/tools/ping.py"
description = "ping"
""",
)
write(
    mixed / "rules/mixed-cap.sample.md",
    """---
title: Sample mixed rule
trigger:
  events: [tool]
  tools: [write]
  paths: ['src/**']
deliver:
  as: inject
topic: mixed-cap.sample
examples:
  - expect: hit
    event: {kind: tool, tool: write, effect: write, paths: [src/a.py], content: "x"}
  - expect: miss
    event: {kind: tool, tool: write, effect: write, paths: [README.md], content: "x"}
---
Check mixed rule.
""",
)
loom("sync")
agents = Path("AGENTS.md").read_text(encoding="utf-8")
absent(agents, "mixed-cap")
absent(agents, "999")
assert Path(".jitr/loom/units/mixed-cap.sample.md").is_file()
contains(loom("modules"), "mixed-cap")

# 4. Non-boolean agents_md is refused cleanly on sync.
write(
    mixed / "module.toml",
    (mixed / "module.toml").read_text(encoding="utf-8").replace("agents_md = false", 'agents_md = "never"'),
)
err = refused(loom, "sync")
contains(err, "agents_md")
