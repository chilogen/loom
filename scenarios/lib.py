"""Checked scenario steps. Importing requires the world built by scenarios/run."""

import atexit
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback
import urllib.request

RUN_MARK = "LOOM_SCENARIO_RUN"
if os.environ.get(RUN_MARK) != "1":
    print(f"run it as: scenarios/run {Path(sys.argv[0]).stem}", file=sys.stderr)
    raise SystemExit(1)
LOOM = Path(os.environ["LOOM"])
GAME = Path(os.environ["GAME"])
EXAMPLE = Path(os.environ["EXAMPLE"])


class StepFailed(AssertionError):
    pass


def command(args, *, input=None, env=None, cwd=None, expected=0, combined=False):
    merged = dict(os.environ, **(env or {}))
    r = subprocess.run(
        list(map(str, args)),
        input=input,
        env=merged,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if (r.returncode != 0) if expected == 0 else (r.returncode == 0):
        frame = next(
            (
                f
                for f in reversed(traceback.extract_stack()[:-1])
                if f.filename != __file__
            ),
            None,
        )
        location = f"{frame.filename}:{frame.lineno}" if frame else "unknown step"
        raise StepFailed(
            f"{location}\ncommand: {args!r}\nexit code: {r.returncode}"
            + (" (expected refusal)" if expected else "")
            + f"\n{r.stdout}{r.stderr}"
        )
    if expected or combined:
        return r.stdout + r.stderr
    if r.stderr:
        sys.stderr.write(r.stderr)
    return r.stdout


def loom(*args, input=None, env=None, **kw):
    return command(["./loom", *args], input=input, env=env, **kw)


def ex(*args, input=None, env=None, **kw):
    return command(
        [sys.executable, LOOM / "loom.py", "--root", EXAMPLE, *args],
        input=input,
        env=env,
        **kw,
    )


def git(*args, **kw):
    return command(["git", *args], **kw)


def sh(cmd, **kw):
    return command(["/bin/sh", "-c", cmd], **kw)


def refused(fn, *args, **kw):
    return fn(*args, expected=1, **kw)


def fail(message):
    raise AssertionError(message)


def jget(text, key):
    v = json.loads(text)
    for k in key.split("."):
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def contains(text, needle):
    if needle not in text:
        fail(f"expected {needle!r} in:\n{text}")


def absent(text, needle):
    if needle in text:
        fail(f"unexpected {needle!r} in:\n{text}")


def write(path, text):
    Path(path).write_text(text)


def framework(name=""):
    fw = Path(str(GAME) + ".framework" + ("." + name if name else ""))
    copy_source(LOOM, fw)
    os.chdir(fw)
    write("loom.lock", ". latest\n")
    Path("VERSION").unlink(missing_ok=True)
    shutil.rmtree("records", ignore_errors=True)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-q", "-m", "framework")
    git("tag", "-a", "v0.1.0", "-m", "first version")
    os.environ["XDG_CACHE_HOME"] = str(GAME) + ".machine"
    loom("setup")
    return fw


def copy_source(src, dst):
    dst = Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for name in git(
        "-C", str(src), "ls-files", "-co", "--exclude-standard", "-z"
    ).split("\0"):
        p = Path(src) / name
        if name and p.is_file():
            target = dst / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)


def verify(cmd):
    p = Path("loom.toml")
    text = p.read_text().split("[module.loom-dev]")[0]
    p.write_text(text + "\n[module.loom-dev]\nverify = " + json.dumps(cmd) + "\n")
    git("commit", "-q", "-m", f"acceptance command: {cmd}", "--", "loom.toml")


def thread_in_review():
    ex("add", "THREAD-2", "fr", "text=flash cue 0.2 s before the parry")
    ex(
        "add",
        "THREAD-2",
        "ac",
        "text=flash appears 0.2 s before the judgment window (automated test)",
    )
    ex("set", "THREAD-2", "status=review")


def by_hand(id, *fields):
    port = ex("open", "--no-browser", "--port", "0", "--print-port").strip()
    atexit.register(lambda: ex("open", "--stop"))
    body = json.dumps({"id": id, "set": dict(f.split("=", 1) for f in fields)}).encode()
    with urllib.request.urlopen(
        urllib.request.Request(
            f"http://127.0.0.1:{port}/judge", body, {"Content-Type": "application/json"}
        )
    ) as r:
        if r.status != 200:
            fail(f"judgment failed: {r.status}")
