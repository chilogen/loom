"""Codex supplies conversation metadata; no generated files are needed here."""

DETECT = ["CODEX_THREAD_ID"]
SESSION = "CODEX_THREAD_ID"
HANDOFF = "harnesses/codex.md"


def outputs(roles, flows) -> dict[str, bytes]:
    return {}
