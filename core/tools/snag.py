"""./loom snag send <SNAG-ID>: hand a framework snag to upstream Loom (if upstream is on GitHub, open an issue). Whether to hand it over is the human's call."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import loom

GITHUB_RE = re.compile(r"^(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?$")


def upstream_github(reg):
    """owner/name of the GitHub repository upstream Loom lives in; when upstream is a local path, look at its origin. Returns an empty string if not found."""
    src = loom.read_lock(reg.root)[0]                               # where the engine comes from, recorded in the lock
    local = reg.root / Path(src).expanduser() if src else None      # with an absolute path, the / operator takes the right side
    if local and not GITHUB_RE.match(src) and local.is_dir():
        src = loom.git("remote", "get-url", "origin", cwd=local, check=False).stdout.strip()
    m = GITHUB_RE.match(src)
    return m.group(1) if m else ""


def handoff(reg, d):
    body = re.sub(r"^# .*\n", "", loom.strip_comments(d.body), count=1).strip()
    body = re.sub(r"[ \t]+$", "", body, flags=re.M)
    return (f"> Loom snag {d.id}: a place where an Agent in project `{reg.root.name}` couldn't proceed with only `./loom` and its hints."
            f"Loom version at the time {d.meta.get('loom_version') or '?'}, reported by {d.meta.get('reported_by') or '?'}.\n"
            f"> Reading this alone should be enough to act; once fixed, write {d.id} in the commit message and prove it per the \"Acceptance\" section.\n\n{body}\n")


def send(reg, id_):
    reg.ledger.refresh()
    pl = loom.Pipeline(reg)
    d = pl.get(id_)
    if d.kind != "snag":
        loom.die(f"{d.id} isn't a snag (SNAG-)")
    if d.status != "open":
        loom.die(f"{d.id} is {d.status}; only open snags can be handed over")
    if problems := [p for p in pl.entry_problems(d, "sent") if "sent_to" not in p]:
        loom.die(f"{d.id} can't be handed upstream yet:\n" + "\n".join("  - " + p for p in problems))
    repo = upstream_github(reg)
    if not repo:
        loom.die("can't find upstream Loom's GitHub repository (the source in loom.lock isn't a GitHub URL, or the local path has no GitHub origin)."
                 f"\nhand the content of ./loom show {d.id} to the upstream maintainers, then ./loom set {d.id} status=sent sent_to=<where it went>")
    if not shutil.which("gh"):
        loom.die("needs the GitHub CLI (gh), logged in with gh auth login")
    # External side effects stay outside the ledger transaction: a rejected ledger push replays the transaction, and the issue must not be opened twice
    r = subprocess.run(["gh", "issue", "create", "-R", repo, "--title", f"[{d.id}] {d.meta.get('title', '')}",
                        "--body-file", "-"], input=handoff(reg, d), capture_output=True, text=True)
    if r.returncode:
        loom.die(f"gh issue create failed:\n{(r.stderr or r.stdout).strip()}")
    url = r.stdout.strip().splitlines()[-1]

    def mark_sent():
        p2 = loom.Pipeline(reg)
        p2.transition(p2.get(d.id), {"status": "sent", "sent_to": url})
    reg.ledger.write(mark_sent, f"{d.id} handed upstream {url}")
    print(f"{d.id} → {url}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "send":
        loom.die("usage: ./loom snag send <SNAG-ID>")
    send(loom.project(), sys.argv[2])
