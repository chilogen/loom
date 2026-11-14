# Scenario: after a review sends work back, the driver keeps dispatching: the implementer changes it again, the reviewer reviews again, until the task is done
# Checks: design/posting.md "Driving is a program" — where things stand is all in the ledger; one send-back shouldn't stall the flow waiting for a timeout
# Approved: quantuzo
from lib import *

p = EXAMPLE / "fake-harness"
write(
    p,
    "#!/usr/bin/env python3\nimport json, os, subprocess, sys\nfrom pathlib import Path\norder=json.loads(Path(sys.argv[1]).read_text())\ndef loom(*args):\n    subprocess.run([sys.executable,os.environ['LOOM']+'/loom.py','--root',os.environ['EXAMPLE'],*args],check=True,env=dict(os.environ,LOOM_ORDER=order['token']))\nid=order['id']\nif order['as']=='implementer':\n    loom('add',id,'approach','text=update the collision layer when ownership switches')\n    loom('add',id,'evidence','text=tests pass')\n    loom('add',id,'fix','fb=BUILD-1#FB-2','repro=flies toward the wall after bouncing','cause=collision layer not updated after ownership switch','before=regression test fails','after=regression test passes')\n    loom('set',id,'status=review')\nelif order['as']=='reviewer':\n    mark=Path(os.environ['EXAMPLE'])/'.rejected-once'\n    if mark.exists():\n        loom('add',id,'review','verdict=pass'); loom('set',id,'status=done')\n    else:\n        mark.touch(); loom('add',id,'review','verdict=reject','text=edge cases not covered'); loom('set',id,'status=todo','owner=')\n",
)
p.chmod(0o755)
out = ex("run", env={"LOOM_RUN": str(p) + " {order}"})
contains(ex("show", "TASK-4"), "reject")
contains(ex("show", "TASK-4"), "status: done")
contains(out, "only things waiting on a human remain")
