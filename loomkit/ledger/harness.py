"""The harness that's connected: find its adapter in the modules (harnesses/<name>.py) and load it.

Adapter conventions:
    DETECT = ["CLAUDECODE"]          # optional: these environment variables present = running inside this harness (ledger commits record the harness from this)
    SESSION = "CLAUDE_CODE_SESSION_ID"   # optional: which environment variable holds the current session's ID (ledger commits record it, used to find the original conversation when tracing back)
    HANDOFF = "harnesses/tool.md"  # optional: entry guide attachment covering model selection, fresh runs and explicit resume
    def outputs(roles, flows) -> dict[str, bytes]   # path relative to the project root → content, written and managed by ./loom sync
"""
from __future__ import annotations

import importlib.util
from pathlib import Path


# ---------------------------------------------------------------- adapters
def adapter_files(*dirs: Path) -> dict[str, Path]:
    """Find harnesses/*.py under these module directories (or directories containing modules)."""
    out: dict[str, Path] = {}
    for d in dirs:
        for f in sorted(d.glob("harnesses/*.py")) + sorted(d.glob("*/harnesses/*.py")) + sorted(d.glob("*/*/harnesses/*.py")):
            out.setdefault(f.stem, f)
    return out


def load_adapter(f: Path):
    spec = importlib.util.spec_from_file_location(f"loom_harness_{f.stem}", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def handoff_guides(reg) -> dict[str, str]:
    """Execution targets come from enabled adapters, independent of native file generation."""
    return {name: guide for name, path in adapter_files(*(m.dir for m in reg.enabled)).items()
            if (guide := getattr(load_adapter(path), "HANDOFF", ""))}
