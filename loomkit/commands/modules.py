"""./loom modules / enable / disable / hook: list, enable and disable modules; fire a hook point by hand."""
from __future__ import annotations

import re
from pathlib import Path

from ..ledger.base import die
from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..assembly.rules import rule_title
from ..assembly.sync import sync
from ..assembly.scaffold import copy_scaffold


def cmd_modules(reg: Registry, a):
    on = {m.name for m in reg.enabled}
    for n, m in reg.available.items():
        mark = "●" if n in on else "○"
        state = reg.activation.module_states.get(n, "available")
        print(f"{mark} {n:<20} {m.origin:<10} {state:<9} v{m.data.get('version', '?'):<7} {m.summary}")
        for r in m.rules():
            print(f"      rule {r.stem:<26} {rule_title(r)}")
    rows = reg.activation.capability_rows()
    if rows:
        print("\nCapabilities:")
        print("\n".join(rows))
    rows = reg.activation.hook_rows(reg.hooks)
    if rows:
        print("\nHook contributions:")
        print("\n".join(rows))
    rows = reg.activation.hook_point_rows()
    if rows:
        print("\nHook points:")
        print("\n".join(rows))
    rows = reg.activation.contribution_rows()
    if rows:
        print("\nDeclarative contributions:")
        print("\n".join(rows))
    if cmds := [n for n, c in reg.commands.items() if not c.get("hidden")]:
        print("\nModule commands: " + "  ".join(f"loom {n}" for n in cmds))
    print("\nLegend: ● enabled  ○ available (loom enable <name>); extension = a project extension in project/extensions/, always enabled")


def write_modules_list(root: Path, names: list[str]):
    f = root / "loom.toml"
    text = f.read_text(encoding="utf-8")
    new = "modules = [" + ", ".join(f'"{n}"' for n in names) + "]"
    if re.search(r"^modules\s*=.*$", text, flags=re.M):
        text = re.sub(r"^modules\s*=.*$", new, text, count=1, flags=re.M)
    else:
        text = new + "\n" + text
    f.write_text(text, encoding="utf-8")


def cmd_enable(reg: Registry, a):
    m = reg.available.get(a.name)
    if not m:
        die(f"no module {a.name} (see loom modules)")
    if m.origin != "upstream":
        die(f"{a.name} is {m.origin}; no need to enable it")
    names = list(reg.config.get("modules", []))
    for r in m.data.get("requires", []):
        if r != "core" and r not in names:
            die(f"{a.name} depends on {r}; run loom enable {r} first")
    if a.name not in names:
        names.append(a.name)
        write_modules_list(reg.root, names)
    copy_scaffold(m, reg.root)
    print(f"enabled {a.name}")
    if m.data.get("setup"):
        print(f"Next: {m.data['setup']}")
    sync(Registry(reg.root))


def cmd_disable(reg: Registry, a):
    names = [n for n in reg.config.get("modules", []) if n != a.name]
    dependents = [m.name for m in reg.enabled if a.name in m.data.get("requires", []) and m.name != a.name]
    if dependents:
        die(f"{', '.join(dependents)} depend on {a.name}")
    write_modules_list(reg.root, names)
    print(f"disabled {a.name} (the project files and deliverables it produced are left untouched)")
    sync(Registry(reg.root))


def cmd_hook(reg: Registry, a):
    pl = Pipeline(reg)
    doc = pl.get(a.id) if a.id else None
    fails = reg.run_hooks(a.point, doc)
    for f in fails:
        print("FAIL " + f)
    return 1 if fails else 0
