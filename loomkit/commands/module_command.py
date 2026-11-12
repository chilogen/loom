"""Commands provided by modules: ./loom <name> … is handed to the module that declares it."""
from __future__ import annotations

import shlex
import subprocess
import sys
from pathlib import Path

from ..ledger.module import Module
from ..ledger.registry import Registry


def run_module_command(root: Path, name: str, args: list[str]) -> int:
    reg = Registry(root)
    c = reg.commands[name]
    m: Module = c["module"]
    cmd = shlex.split(c["run"].replace("{python}", sys.executable).replace("{module}", str(m.dir))) + args
    return subprocess.run(cmd, cwd=root, env=reg.env(m, f"command:{name}")).returncode
