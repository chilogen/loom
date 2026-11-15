# Scenario: supported harnesses supply their source automatically; explicit, ambiguous and unavailable metadata are recorded honestly without blocking posting or requiring generated harness files
# Checks: REQ-11 "Read the source metadata already supplied by the caller"
# Approved: quantuzo
from lib import *

for key in (
    "LOOM_HARNESS", "LOOM_SESSION", "LOOM_AGENT", "LOOM_ORDER", "LOOM_BY_HAND",
    "LOOM_GATE_BY", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CODEX_THREAD_ID",
    "CODEX_SESSION_ID", "CODEX_CI",
):
    os.environ.pop(key, None)

# This project does not generate Claude or Codex configuration files.
absent((EXAMPLE / "loom.toml").read_text(), "harnesses")


def source(env, expected_harness, expected_session=""):
    ex("add", "THREAD-1", "fr", "text=source metadata remains optional", env=env)
    message = git("-C", EXAMPLE, "log", "-1", "--format=%B", "refs/loom/ledger")
    trailers = {}
    for line in message.splitlines():
        if line.startswith("Loom-") and ": " in line:
            key, value = line.split(": ", 1)
            trailers[key] = value
    assert trailers.get("Loom-Harness") == expected_harness, message
    assert trailers.get("Loom-Session", "") == expected_session, message
    absent(message, "Loom-Agent:")


source({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "claude-conversation"},
       "claude", "claude-conversation")
source({"CODEX_THREAD_ID": "codex-conversation", "CODEX_SESSION_ID": "not-the-thread"},
       "codex", "codex-conversation")
source({"CODEX_SESSION_ID": "not-a-thread-identifier"}, "unknown")
source({}, "unknown")
source({"UNSUPPORTED_HARNESS_SESSION": "unrecognized-conversation"}, "unknown")
source({"CLAUDECODE": "1"}, "claude")
source({"CLAUDECODE": "1", "CLAUDE_CODE_SESSION_ID": "claude-conversation",
        "CODEX_THREAD_ID": "codex-conversation"}, "unknown")
source({"LOOM_HARNESS": "codex", "CLAUDECODE": "1",
        "CLAUDE_CODE_SESSION_ID": "claude-conversation",
        "CODEX_THREAD_ID": "codex-conversation"}, "codex", "codex-conversation")
source({"LOOM_HARNESS": "custom-tool", "CLAUDECODE": "1",
        "CLAUDE_CODE_SESSION_ID": "not-custom-tool"}, "custom-tool")
source({"LOOM_HARNESS": "custom-tool", "LOOM_SESSION": "opaque-reference",
        "CODEX_THREAD_ID": "not-custom-tool"}, "custom-tool", "opaque-reference")
source({"LOOM_SESSION": "legacy-explicit-session"}, "unknown", "legacy-explicit-session")
