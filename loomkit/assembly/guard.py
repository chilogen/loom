"""Script judgments for rules: how judgment functions in module commands, called by jit-rules, receive events and report results."""
from __future__ import annotations

import json
import sys


def read_event() -> dict:
    try:
        ev = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}
    return ev.get("event", ev) if isinstance(ev, dict) else {}


def guard_main(guards: dict, name: str):
    """Judgments in module commands that rules call: exit code 0 = violation, 1 = fine, 2 = can't tell (jitr delivers anyway, doesn't block)."""
    if name not in guards:
        print(f"unknown judgment: {name} (available: {' '.join(guards)})", file=sys.stderr)
        sys.exit(2)
    try:
        hit = guards[name](read_event())
    except SystemExit as e:
        if isinstance(e.code, int):
            raise
        print(e.code, file=sys.stderr)
        sys.exit(2)
    except Exception as e:  # noqa: BLE001
        print(f"judgment {name} errored: {e!r}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0 if hit else 1)
