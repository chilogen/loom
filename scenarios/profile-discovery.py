# Scenario: A driver sees applicable profiles and can read every role in a named profile.
# Checks: REQ-58, the driver filters discovery and leaves the division of work intact.
from lib import Path, absent, contains, loom

loom("enable", "playable-acceptance")
loom("enable", "profiles")
profiles = Path("project/profiles")
profiles.mkdir(parents=True, exist_ok=True)
assignments = """
[roles]
developer = { harness = "antigravity", model = "gemini-3", session = "resume-or-new" }
play-acceptor = { harness = "codex", model = "gpt-5", session = "fresh" }
"""
(profiles / "shared.toml").write_text(assignments)
(profiles / "studio.toml").write_text('drivers = ["antigravity"]\nwhen = "Studio builds"' + assignments)

choices = loom("profile", env={"CODEX_THREAD_ID": "driver"})
contains(choices, "shared")
absent(choices, "studio")
contains(loom("profile", "--harness", "antigravity"), "Studio builds")
chosen = loom("profile", "studio", env={"CODEX_THREAD_ID": "driver"})
for field in ("developer", "antigravity", "gemini-3", "resume-or-new",
              "play-acceptor", "codex", "gpt-5", "fresh"):
    contains(chosen, field)
