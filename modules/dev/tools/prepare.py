"""When a workspace becomes ready (workspace:ready): the project's preparation command ([module.dev] prepare) runs inside it.
Unset, nothing runs. A failure refuses with the command's output; whoever prepared the workspace hasn't claimed anything yet."""
import os
import subprocess
import sys

cmd = os.environ.get("LOOM_CFG_PREPARE", "").strip()
if cmd:
    r = subprocess.run(cmd, shell=True, cwd=os.environ["LOOM_ROOT"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"preparation didn't pass (`{cmd}`):\n{(r.stdout + r.stderr).strip()}")
