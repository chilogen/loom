"""What playtest-kit's hooks share: resolving commits, a build's observations and feedback, and whether its triage still counts."""
import subprocess

import loom


def commit_of(root, ref: str) -> str:
    """The full commit a ref names; empty if it names none."""
    r = subprocess.run(["git", "rev-parse", "-q", "--verify", f"{ref}^{{commit}}"], cwd=root, capture_output=True, text=True)
    return r.stdout.strip() if ref and r.returncode == 0 else ""


def items(pl, build, name: str) -> list[dict]:
    e = pl.reg.entry("build", name)
    return [it["fields"] for it in loom.entry_items(build, e) if not it.get("loose")]


def why_not_cleared(pl, build) -> list[str]:
    """Why a release can't stand on this build: not triaged, its triage outdated by changed feedback, feedback without a destination, critical feedback."""
    if build.status != "triaged":
        return [f"{build.id} is {build.status}, not triaged: a human triages its feedback first"]
    out = [f"{build.id}: its feedback changed after {build.meta.get('triaged_by') or 'the'} triage; waiting for a human to triage it again (./loom next human)"
           for g in loom.outdated(pl.reg, build) if g["id"] == "triage"]
    fbs = items(pl, build, "fb")
    out += [f"{build.id}#{f['id']} has no destination yet" for f in fbs if not f.get("route")]
    out += [f"{build.id}#{f['id']} is critical: {f['text']}" for f in fbs if f.get("severity") == "critical"]
    return out
