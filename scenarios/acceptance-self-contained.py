# Scenario: scenarios/run gives the scenarios no model credentials from the shell that started it, and says how long each scenario took and the whole run took — for a passing and a failing scenario alike
# Checks: REQ-28 Design "Acceptance reaches nothing outside the machine"; "The run says how long it took"
# Approved: quantuzo
import os, re, subprocess
from pathlib import Path
from lib import *

probes = Path(os.environ["GAME"] + ".probes")
probes.mkdir()
(probes / "no-keys.py").write_text(
    "import os\nfrom lib import *\n"
    "for key in ('TYPESAFE_API_KEY', 'OPENAI_API_KEY'):\n"
    "    if os.environ.get(key):\n        fail(key + ' reached the scenario')\n"
)
(probes / "fails.py").write_text("from lib import *\nfail('this one fails')\n")
env = dict(os.environ, TYPESAFE_API_KEY="from-the-shell", OPENAI_API_KEY="from-the-shell")
r = subprocess.run([f"{os.environ['LOOM']}/scenarios/run", str(probes / "no-keys.py"), str(probes / "fails.py")],
                   env=env, capture_output=True, text=True)
out = r.stdout + r.stderr
seconds = r"\d+(?:\.\d+)?\s?s\b"
assert r.returncode != 0, out
if not re.search(rf"^PASS no-keys\b.*{seconds}", out, re.M):
    fail(f"the probe saw a model key, or its line has no time:\n{out}")
if not re.search(rf"^FAIL fails\b.*{seconds}", out, re.M):
    fail(f"the failing line has no time:\n{out}")
last = out.strip().splitlines()[-1]
if not re.search(seconds, last) or last.startswith(("PASS", "FAIL")):
    fail(f"the run doesn't end with its total time:\n{out}")
