# Scenario: the framework's bundled examples and a freshly created game repository both check clean
# Checks: the baseline before release — the examples pass check; a new repository passes check, and its generated files are up to date
# Approved: quantuzo
from lib import *

command(
    [
        sys.executable,
        LOOM / "loom.py",
        "--root",
        LOOM / "modules/weave/examples",
        "check",
    ]
)
loom("check")
loom("sync", "--check")
