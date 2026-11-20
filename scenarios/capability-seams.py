# Scenario: modules depend on a named capability instead of a concrete provider or module order; the inventory shows a missing provider as waiting, one provider as active, duplicate single providers as invalid without choosing by order, and a dependency cycle as invalid, while check names every participant and says an explicit composite provider is needed to combine implementations
# Checks: REQ-42 Design 3 "A capability seam has an explicit definition, providers and consumers"
from lib import *


def extension(name, body):
    p = EXAMPLE / "project/extensions" / name
    p.mkdir(parents=True)
    write(
        p / "module.toml",
        f'name = "{name}"\nversion = "0.1.0"\nsummary = "{name}"\n\n{body}\n',
    )
    return p


def gone(name):
    shutil.rmtree(EXAMPLE / "project/extensions" / name)


# The consumer defines the stable seam, but does not name an implementation.
extension(
    "desk",
    '[[capabilities]]\nname = "renderer"\ncardinality = "one"\ncontract = ["format"]\n\n'
    '[[consumes]]\ncapability = "renderer"\nrequired = true',
)
inventory = ex("modules")
contains(inventory, "renderer")
contains(inventory, "waiting")
contains(inventory, "desk")
contains(refused(ex, "check"), "renderer")

# A provider satisfies the seam regardless of where its module appears in configuration.
extension(
    "paper",
    '[[provides]]\ncapability = "renderer"\ncontract = { format = "paper" }',
)
inventory = ex("modules")
contains(inventory, "renderer")
contains(inventory, "paper")
contains(inventory, "active")
ex("check")

# A second direct provider is ambiguity, not an implicit last-one-wins override.
extension(
    "screen",
    '[[provides]]\ncapability = "renderer"\ncontract = { format = "screen" }',
)
inventory = ex("modules")
for text in ("renderer", "paper", "screen", "invalid"):
    contains(inventory, text)
problem = refused(ex, "check")
for text in ("renderer", "paper", "screen", "composite"):
    contains(problem, text)
gone("screen")

# Capability dependencies, not module list order, define activation; cycles are diagnosed.
extension(
    "loop-a",
    '[[capabilities]]\nname = "alpha"\ncardinality = "one"\n\n'
    '[[provides]]\ncapability = "alpha"\n\n'
    '[[consumes]]\ncapability = "beta"\nrequired = true',
)
extension(
    "loop-b",
    '[[capabilities]]\nname = "beta"\ncardinality = "one"\n\n'
    '[[provides]]\ncapability = "beta"\n\n'
    '[[consumes]]\ncapability = "alpha"\nrequired = true',
)
cycle = refused(ex, "check")
for text in ("cycle", "alpha", "beta", "loop-a", "loop-b"):
    contains(cycle.lower(), text)
