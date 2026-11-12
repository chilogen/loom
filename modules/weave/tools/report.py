"""./loom report: record a problem or change request as feedback (FB), attached to a build.

Change requests that don't come from the spec (bugs, small changes, infrastructure, problems you run into) are always recorded as feedback first. Where they go is a human's triage:
What Agents find only gets a suggestion and waits for human triage; what a human asks for in person (--said-by) is triaged on the spot.
"""
import argparse
import os

import loom

CRITERIA = """Criteria (if you can't tell, hand it to a human: no --said-by, wait for human triage):
  Behavior deviates from the spec (there's a matching FR / AC, and it came out differently)  → to-fix
  The fix would change the experience or values                           → new thread
  No matching spec entry can be found                           → new thread
  Problems seen in a prototype aren't feedback: write them into that thread's tuning log or open questions"""


def main_head(reg):
    if not loom.is_git(reg.root):
        return ""
    main = reg.config.get("module", {}).get("branching", {}).get("main", "main")
    r = loom.git("rev-parse", "--short", "--verify", "-q", main, cwd=reg.root, check=False)
    return r.stdout.strip() if r.returncode == 0 else ""


def report(reg, a):
    pl = loom.Pipeline(reg)
    e = reg.entry("build", "fb")
    suggest = a.suggest or "to-fix"
    if suggest not in e.enums.get("suggest", [suggest]):
        loom.die(f"--suggest can only be: {' / '.join(e.enums['suggest'])}\n{CRITERIA}")
    by = a.by or os.environ.get("LOOM_AGENT", "").strip() or loom.actor()
    why = a.why or (f"{a.said_by} asked for it in person" if a.said_by else "")
    if not why:
        loom.die("--why \"<why you suggest this destination, against the criteria below>\"\n" + CRITERIA)
    if a.build:
        b = pl.get(a.build)
        if b.kind != "build":
            loom.die(f"{a.build} isn't a build")
    elif builds := pl.of("build"):
        b = max(builds, key=lambda x: x.id)              # no build specified: attach to the latest
    else:                                                 # no build at all yet: make the first one for main
        sha = main_head(reg)
        b = loom.create(reg, "build", f"main {sha}".strip(), sets=[f"commit={sha}"] if sha else None, quiet_hooks=True)
        print(f"  ↳ no build at all yet: created {b.id} for main (→ loom-integrator builds it)")
        pl = loom.Pipeline(reg)
        b = pl.get(b.id)
    source = f"raised by {a.said_by}" if a.said_by else f"found by {by}"
    reg.ledger.note("entry", b.id, f"add {e.name}", rank=3, Entry=e.name)
    ref, line = loom.entry_add(b, e, {"severity": a.severity, "text": f"{a.text} ({source})", "suggest": suggest,
                                      "why": why, "at": a.at or ""})
    loom.save_doc(b, {"updated": loom.today()})
    print(f"{b.id}#{ref}  {line}")
    if not a.said_by:
        print("  ↳ waiting for human triage (listed by ./loom next human). Carry on with what you're doing; don't start changing it.")
    elif suggest == "to-fix":
        loom.entry_resolve(b, ref, f"to-fix ({a.said_by})", reg)
        loom.save_doc(b, {"updated": loom.today()})
        print("  ↳ triaged as to-fix: planning will bundle it with similar to-fix items into a task (./loom next production)")
    elif suggest == "new thread":
        t = loom.create(reg, "thread", a.text, from_=[f"{b.id}#{ref}"], gate_by=a.said_by, quiet_hooks=True)
        print(f"  ↳ the core experience is left for {a.said_by} to write in their own words (./loom show {t.id})")
    else:
        loom.entry_resolve(b, ref, f"ignore: {why} ({a.said_by})", reg)
        loom.save_doc(b, {"updated": loom.today()})
    print(CRITERIA)


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="loom report", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", metavar="symptom")
    p.add_argument("--by", help="who found it (default: LOOM_AGENT or the git user)")
    p.add_argument("--said-by", metavar="human", help="asked for by a human in person: triaged on the spot, destination given with --suggest")
    p.add_argument("--suggest", help="to-fix / new thread / ignore (criteria in the command output)")
    p.add_argument("--why", help="why this destination")
    p.add_argument("--severity", default="minor", choices=["critical", "major", "minor"])
    p.add_argument("--build", metavar="BUILD-ID", help="which build it was seen on (default: the latest)")
    p.add_argument("--at", metavar="commit", help="what you saw isn't a build (running main locally, in development): record the commit")
    a = p.parse_args()
    if a.said_by and not a.suggest:
        loom.die("what a human asks for in person is triaged on the spot: write the destination with --suggest.\n" + CRITERIA)
    reg = loom.project()
    reg.ledger.write(lambda: report(reg, a))
