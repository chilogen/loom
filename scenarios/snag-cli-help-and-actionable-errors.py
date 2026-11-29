# Scenario: loom snag -h and loom snag send -h are self-explanatory, and GitHub CLI failures report actionable recovery errors instead of raw Python tracebacks
# Checks: REQ-48 Design "3. Self-explanatory CLI help and actionable errors"
from lib import *
import stat


subprocess.run(["git", "-C", LOOM, "remote", "remove", "origin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
git("-C", LOOM, "remote", "add", "origin", "https://github.com/acme/loom.git")

# 1. CLI help for loom snag and loom snag send is self-explanatory (not intercepted to a one-liner).
top_help = loom("snag", "-h")
contains(top_help, "send")
send_help = loom("snag", "send", "-h")
contains(send_help, "--link")
contains(send_help, "--create")
contains(send_help.lower(), "uuid")

# 2. GitHub CLI failures during search or auth report actionable errors without raw Python tracebacks.
fake = Path(str(GAME) + ".send-errors")
fake.mkdir()
mode = fake / "mode"
gh = fake / "gh"
write(gh, r'''#!/usr/bin/env python3
import os, sys
m = open(os.environ["GH_MODE"]).read().strip()
if m == "auth":
    print("To get started with GitHub CLI, please run:  gh auth login", file=sys.stderr)
    raise SystemExit(1)
print("gh: Not Found (HTTP 404)", file=sys.stderr)
raise SystemExit(1)
''')
gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"], "GH_MODE": str(mode), "LOOM_GATE_BY": "quantuzo"}

snag = loom("new", "snag", "Snag send errors should be readable").split()[0]
for section, text in {
    "doing": "Sending a framework snag upstream.",
    "need": "Clear CLI help and actionable errors when gh fails.",
    "tried": "Ran ./loom snag send with an unauthenticated or failing gh.",
    "gap": "A raw Python traceback appeared with no recovery guidance.",
    "proposal": "Explain what failed, local snag state, and the recovery command.",
    "accept": "Errors name the failed step and recovery command with no Python traceback.",
}.items():
    loom("write", snag, section, input=text)

mode.write_text("404")
err_404 = refused(loom, "snag", "send", snag, env=env)
absent(err_404, "Traceback (most recent call last)")
contains(err_404, "404")
contains(err_404, snag)

mode.write_text("auth")
err_auth = refused(loom, "snag", "send", snag, env=env)
absent(err_auth, "Traceback (most recent call last)")
contains(err_auth, "gh auth login")
