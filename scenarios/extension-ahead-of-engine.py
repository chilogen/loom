# Scenario: when a practice declares a gate or a to-do line on a kind the locked engine doesn't have yet (one a newer core brings), ./loom keeps working and skips them; ./loom check warns, naming the kind
# Checks: design/project.md "The engine doesn't live in the project": a breakage only affects the product, the tool changes only at a moment humans know about (confirmed with REQ-1); guards FIX-2
# Approved: quantuzo
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import contains, framework, loom

framework()
p = Path('project/extensions/loom-dev/module.toml')
p.write_text(p.read_text() + '''
[[gates]]
id = "widget-ok"
name = "Approve widget"
kind = "widget"
from = "open"
to = ["done"]
fields = ["widget_by"]

[[inbox]]
who = "dev"
title = "Widgets to build"
kind = "widget"
statuses = ["open"]
''')
loom('next')
loom('new', 'requirement', 'readable page')
contains(loom('next'), 'REQ-1')
contains(loom('check', combined=True), 'widget')
