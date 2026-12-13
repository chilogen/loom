"""Antigravity CLI supplies conversation metadata and needs no generated files."""

DETECT = ["ANTIGRAVITY_AGENT"]
SESSION = "ANTIGRAVITY_CONVERSATION_ID"
HANDOFF = "harnesses/antigravity.md"


def outputs(roles, flows) -> dict[str, bytes]:
    return {}
