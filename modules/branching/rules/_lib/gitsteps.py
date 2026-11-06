# Inlined into rules by ./loom sync: split a shell command into git steps, tracking cd, git -C and checkout/switch.
import json
import os
import re
import shlex
import subprocess
import sys

EV = json.load(sys.stdin)
EV = EV.get("event", EV)


def git(cwd, *args):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    except OSError:
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def steps(ev):
    """Yields (directory, branch at the time, git subcommand, args) in order."""
    cwd = ev.get("cwd") or os.getcwd()
    override = None
    for part in re.split(r"&&|\|\||;|\n", ev.get("shell") or ""):
        try:
            words = shlex.split(part, comments=True)
        except ValueError:
            words = part.split()
        while words and re.match(r"^\w+=", words[0]):
            words = words[1:]
        if not words:
            continue
        if words[0] == "cd" and len(words) > 1:
            cwd = os.path.normpath(os.path.join(cwd, os.path.expanduser(words[1])))
            override = None
            continue
        if words[0] != "git":
            continue
        i, here = 1, cwd
        while i < len(words) and words[i].startswith("-"):
            if words[i] in ("-C", "-c") and i + 1 < len(words):
                if words[i] == "-C":
                    here = os.path.normpath(os.path.join(cwd, words[i + 1]))
                i += 2
            else:
                i += 1
        if i >= len(words):
            continue
        sub, rest = words[i], words[i + 1:]
        branch = override if here == cwd and override else git(here, "rev-parse", "--abbrev-ref", "HEAD")
        yield here, branch, sub, rest
        if sub in ("checkout", "switch") and here == cwd:
            rest = rest[:rest.index("--")] if "--" in rest else rest
            names = [a for a in rest if not a.startswith("-")]
            if names and (sub == "switch" or len(names) == 1 or {"-b", "-B"} & set(rest)):
                override = names[0]          # git switch [-c] <branch> [start] / git checkout [-b] <branch> [start]


def commit_message(cmd):
    """First line of the commit message; None if it can't be told."""
    m = re.search(r"<<-?\s*['\"]?(\w+)['\"]?\s*\n(.*?)\n\s*\1\b", cmd, re.S)
    if m:
        return next((l.strip() for l in m.group(2).splitlines() if l.strip()), "")
    m = re.search(r"\scommit\b.*?\s-[a-zA-Z]*m\s*(?:\"([^\"]*)\"|'([^']*)'|(\S+))", cmd, re.S)
    if m:
        return (m.group(1) or m.group(2) or m.group(3) or "").strip()
    return None
