"""Adapter output: translate roles and guides into the native format of each harness chosen in loom.toml harnesses."""
from __future__ import annotations

from ..ledger.base import die
from ..ledger.harness import adapter_files, load_adapter
from ..ledger.roles import flows, roles


def harness_outputs(reg) -> dict[str, bytes]:
    found = adapter_files(*(m.dir for m in reg.enabled))
    out: dict[str, bytes] = {}
    names = reg.config.get("harnesses", [])
    for name in names:
        if name not in found:
            die(f"{name!r} in loom.toml harnesses has no adapter; available: {' '.join(found) or 'none'}"
                "(harnesses not in the list read AGENTS.md directly and get content with ./loom role / guide)")
        rs, fs = roles(reg), flows(reg)
        for path, data in load_adapter(found[name]).outputs(rs, fs).items():
            if path in out:
                die(f"adapter {name} and another adapter both want to generate {path}")
            out[path] = data
    return out
