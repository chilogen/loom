"""Independent playable acceptance of an exact requirement candidate."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import loom


SCENARIO_REF_RE = re.compile(r"^\s*-\s+([^:\s]+)\s*(?::|—|–|-)")
SCENARIO_BULLET_RE = re.compile(r"^\s*-\s+\S")
SCENARIO_EXAMPLE = "- <reference>: <behavior> (e.g. - reset-cart: resetting returns the cart to its start)"


def die(message: str):
    loom.die(f"playable acceptance: {message}")


def scenario_references(requirement) -> list[str]:
    """Stable references at the start of approved scenario list items."""
    out = []
    for line in requirement.section("@scenarios").splitlines():
        match = SCENARIO_REF_RE.match(line)
        if match:
            out.append(match.group(1))
    return out


def require_valid_scenarios(requirement) -> list[str]:
    """Validate that @scenarios has readable, non-empty, unique canonical scenario references."""
    refs = []
    unreadable = []
    for line in requirement.section("@scenarios").splitlines():
        match = SCENARIO_REF_RE.match(line)
        if match:
            refs.append(match.group(1))
        elif SCENARIO_BULLET_RE.match(line):
            unreadable.append(line.strip())
    if unreadable:
        die(
            f"{requirement.id} has unreadable approved scenario items ({'; '.join(unreadable[:3])}); "
            f"format each line as {SCENARIO_EXAMPLE}"
        )
    if not refs:
        die(
            f"{requirement.id} has no readable approved scenario references; "
            f"format each line as {SCENARIO_EXAMPLE}"
        )
    duplicates = sorted({x for x in refs if refs.count(x) > 1})
    if duplicates:
        die(
            f"{requirement.id} has duplicate approved scenario references: {', '.join(duplicates)}; "
            f"each line must use a unique reference as {SCENARIO_EXAMPLE}"
        )
    return refs


def check_scenarios():
    reg = loom.project()
    pl = loom.Pipeline(reg)
    requirement = pl.get(os.environ["LOOM_ID"])
    require_valid_scenarios(requirement)


def source_requirement(pl, acceptance):
    sources = [pl.docs[x] for x in acceptance.lst("from") if x in pl.docs and pl.docs[x].kind == "requirement"]
    if len(sources) != 1:
        die(f"{acceptance.id} must come from exactly one requirement")
    return sources[0]


def assessments(reg, acceptance) -> list[dict]:
    entry = reg.entry("acceptance", "assessment")
    return [x["fields"] for x in loom.entry_items(acceptance, entry) if not x.get("loose")]


def git_output(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if result.returncode:
        die((result.stderr or result.stdout).strip())
    return result.stdout.strip()


def candidate_at(root: Path) -> str:
    return git_output(root, "rev-parse", "HEAD")


def require_clean_candidate(reg, requirement):
    allowed = f"{reg.setting('work_records')}/{requirement.id}.md"
    dirty = []
    result = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=reg.root,
        capture_output=True,
        text=True,
        check=True,
    )
    for line in result.stdout.splitlines():
        path = line[3:].strip('"')
        if path != allowed:
            dirty.append(path)
    if dirty:
        die("commit the candidate before submitting it; uncommitted paths: " + ", ".join(dirty[:5]))


def submit(requirement_id: str):
    reg = loom.project()
    pl = loom.Pipeline(reg)
    requirement = pl.get(requirement_id)
    if requirement.kind != "requirement" or requirement.status != "building":
        die(f"{requirement.id} is {requirement.status}; submit a building requirement")
    require_clean_candidate(reg, requirement)
    candidate = candidate_at(reg.root)
    design_basis = str(requirement.meta.get("basis_design") or "")
    scenarios_basis = str(requirement.meta.get("basis_scenarios") or "")
    if not design_basis or not scenarios_basis:
        die(f"{requirement.id} needs confirmed Design and approved Scenarios")
    require_valid_scenarios(requirement)

    existing = [a for a in pl.of("acceptance") if requirement.id in a.lst("from") and a.status == "pending"
                and str(a.meta.get("candidate")) == candidate]
    if existing:
        die(f"{existing[-1].id} already awaits independent acceptance of current candidate {candidate[:12]}")

    def write():
        loom.create(
            reg,
            "acceptance",
            f"play {requirement.id} candidate {candidate[:12]}",
            from_=[requirement.id],
            sets=[f"candidate={candidate}", f"design_basis={design_basis}", f"scenarios_basis={scenarios_basis}", "status=pending"],
            quiet_hooks=True,
        )

    reg.ledger.write(write)


def format_assessments(reg, acceptance) -> str:
    rows = assessments(reg, acceptance)
    return "\n".join(
        f"- {x['scenario']}: {x['outcome']} — {x['observation']}" +
        (f" (evidence: {x['evidence']})" if x.get("evidence") else "")
        for x in rows
    )


def context():
    reg = loom.project()
    pl = loom.Pipeline(reg)
    doc = pl.get(os.environ["LOOM_ID"])
    if doc.kind == "acceptance":
        requirement = source_requirement(pl, doc)
        if str(doc.meta.get("design_basis")) != str(requirement.meta.get("basis_design")) or \
                str(doc.meta.get("scenarios_basis")) != str(requirement.meta.get("basis_scenarios")):
            die(f"{doc.id}'s approved basis is stale; submit the current requirement again")
        refs = require_valid_scenarios(requirement)
        print(f"Candidate: {doc.meta.get('candidate')}\n")
        print("# Confirmed Design\n" + requirement.section("@design").strip() + "\n")
        print("# Approved Scenarios\n" + requirement.section("@scenarios").strip())
        print("\n# Required Scenario References\n" + "\n".join(f"- scenario={ref}" for ref in refs))
        earlier = [a for a in pl.of("acceptance") if requirement.id in a.lst("from") and a.id != doc.id
                   and a.status in ("failed", "unable")]
        if earlier:
            previous = earlier[-1]
            print(f"\n# Prior unsuccessful observations ({previous.id}, {previous.status})\n" + format_assessments(reg, previous))
    elif doc.kind == "requirement":
        unsuccessful = [a for a in pl.of("acceptance") if doc.id in a.lst("from") and a.status in ("failed", "unable")]
        if unsuccessful:
            latest = unsuccessful[-1]
            print(f"# Latest playable-acceptance observations ({latest.id}, {latest.status})\n" + format_assessments(reg, latest))


def validate_verdict(expected_status: str):
    reg = loom.project()
    pl = loom.Pipeline(reg)
    acceptance = pl.get(os.environ["LOOM_ID"])
    requirement = source_requirement(pl, acceptance)
    if acceptance.meta.get("owner") != "play-acceptor":
        die(f"{acceptance.id} needs an independent play-acceptor order before a verdict")
    expected = require_valid_scenarios(requirement)
    rows = assessments(reg, acceptance)
    names = [x["scenario"] for x in rows]
    duplicate = sorted({x for x in names if names.count(x) > 1})
    missing = [x for x in expected if x not in names]
    extra = [x for x in names if x not in expected]
    problems = []
    if missing:
        problems.append("missing assessments: " + ", ".join(missing))
    if duplicate:
        problems.append("duplicate assessments: " + ", ".join(duplicate))
    if extra:
        problems.append("not approved scenarios: " + ", ".join(extra))
    outcomes = [x["outcome"] for x in rows]
    if expected_status == "passed" and any(x != "pass" for x in outcomes):
        problems.append("passed requires every scenario outcome to be pass")
    if expected_status == "failed" and ("fail" not in outcomes or "unable" in outcomes):
        problems.append("failed requires at least one fail and no unable outcome")
    if expected_status == "unable" and "unable" not in outcomes:
        problems.append("unable requires at least one unable outcome")
    if problems:
        die(f"{acceptance.id} cannot become {expected_status}: " + "; ".join(problems))


def require_current_pass():
    reg = loom.project()
    pl = loom.Pipeline(reg)
    requirement = pl.get(os.environ["LOOM_ID"])
    candidate = candidate_at(reg.root)
    runs = [a for a in pl.of("acceptance") if requirement.id in a.lst("from")]
    current = [a for a in runs if str(a.meta.get("candidate")) == candidate]
    passed = [a for a in current if a.status == "passed"]
    if passed:
        return
    if current:
        latest = current[-1]
        die(f"independent acceptance {latest.id} of current candidate {candidate[:12]} is {latest.status}, not passed")
    old_pass = next((a for a in reversed(runs) if a.status == "passed"), None)
    if old_pass:
        die(f"independent acceptance {old_pass.id} passed {str(old_pass.meta.get('candidate'))[:12]}, but that pass is stale for current candidate {candidate[:12]}; submit it again")
    die(f"independent acceptance is required for current candidate {candidate[:12]}; submit it with ./loom acceptance submit {requirement.id}")


def main():
    args = sys.argv[1:]
    if args[:1] == ["submit"] and len(args) == 2:
        submit(args[1])
    elif args == ["check-scenarios"]:
        check_scenarios()
    elif args == ["context"]:
        context()
    elif args[:1] == ["verdict"] and len(args) == 2:
        validate_verdict(args[1])
    elif args == ["require-pass"]:
        require_current_pass()
    else:
        die("usage: ./loom acceptance submit <REQ-ID>")


if __name__ == "__main__":
    main()

