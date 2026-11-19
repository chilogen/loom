# Scenario: the duplicate notice printed while creating a deliverable uses its proposed title and about values through the same weighted search as ./loom about, presents the same existing candidates in the same order with reasons, and suggests without blocking creation
# Checks: REQ-44 Design 3-4 (explainable weighted coverage; search suggests and ./loom new shares it)
from lib import *


loom("new", "requirement", "Upstream outcome returns downstream", "--set", "about=snag")
loom("write", "REQ-1", "want", input="A repair result must sync to the downstream project.\n")
loom("new", "requirement", "Sync editor settings", "--set", "about=settings")

query = ("downstream", "snag", "repair", "sync")
found = loom("about", *query)
if not (found.index("REQ-1") < found.index("REQ-2")):
    fail(f"the direct search ranked the candidates unexpectedly:\n{found}")

# There is deliberately no about value on the new requirement: its natural-
# language title alone must run the same duplicate search. A candidate is advice,
# not a refusal, so REQ-3 is still created.
created = loom("new", "requirement", "Downstream snag repair sync")
contains(created, "REQ-3")
contains(created, "REQ-1")
contains(created, "REQ-2")
if not (created.index("REQ-1") < created.index("REQ-2")):
    fail(f"creation and direct search ranked the candidates differently:\n{created}")
for field in ("about", "title", "Wanted"):
    contains(created, field)

# An exact proposed concept also goes through this matcher and remains the
# strongest evidence; it is reported, but does not block the distinct work.
created = loom(
    "new",
    "requirement",
    "A distinct settings export",
    "--set",
    "about=settings,export",
)
contains(created, "REQ-4")
contains(created, "REQ-2")
contains(created, "about")
