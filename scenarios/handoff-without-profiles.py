# Scenario: A person can request a one-time cross-harness handoff without profiles.
# Checks: REQ-58, one shared guide for direct and saved assignments.
from lib import contains, loom

guide = loom("guide")
contains(guide, "for this task")
for target, launch in (("codex", "codex exec"), ("antigravity", "agy --model")):
    help_file = f"harnesses/{target}.md"
    contains(guide, help_file)
    contains(loom("guide", "loom", help_file), launch)
