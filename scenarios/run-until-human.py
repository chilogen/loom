# Scenario: with no conversation open, the driver still finishes what can be done; it stops by itself when only human work is left
# Checks: design/posting.md "Driving is a program", "The harness is a swappable executor"
# Approved: quantuzo
from lib import *

p = EXAMPLE / "fake-harness"
write(
    p,
    "#!/usr/bin/env python3\nimport json, os, subprocess, sys\nfrom pathlib import Path\norder=json.loads(Path(sys.argv[1]).read_text())\ndef loom(*args):\n    subprocess.run([sys.executable,os.environ['LOOM']+'/loom.py','--root',os.environ['EXAMPLE'],*args],check=True,env=dict(os.environ,LOOM_ORDER=order['token']))\nid=order['id']\nif order['as']=='implementer':\n    loom('add',id,'approach','text=update the collision layer when ownership switches')\n    loom('add',id,'evidence','text=tests pass')\n    loom('add',id,'fix','fb=BUILD-1#FB-2','repro=flies toward the wall after bouncing','cause=collision layer not updated after ownership switch','before=regression test fails','after=regression test passes')\n    loom('set',id,'status=review')\nelif order['as']=='reviewer':\n    loom('add',id,'review','verdict=pass'); loom('set',id,'status=done')\n",
)
p.chmod(0o755)
out = ex("run", env={"LOOM_RUN": str(p) + " {order}"})
contains(ex("show", "TASK-4"), "status: done")
contains(out, "only things waiting on a human remain")
contains(ex("run"), "only things waiting on a human remain")
