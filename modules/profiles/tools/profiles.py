"""Read the project's role assignments without acquiring work or launching a worker."""
import argparse
import os
from pathlib import Path
import re
import tomllib

import loom


DIRECTORY = Path("project/profiles")
NAME = re.compile(r"[\w][\w.-]*")
MODEL = re.compile(r"[\w][\w./:+@-]*")
SESSIONS = ("fresh", "resume", "resume-or-new")


def fields(table, allowed, prefix=""):
    for key in table.keys() - allowed:
        raise ValueError(f"{prefix}{key}: unknown field")


def validate(profile, roles, targets):
    fields(profile, {"description", "drivers", "when", "roles"})
    for key in ("description", "when"):
        if key in profile and not isinstance(profile[key], str):
            raise ValueError(f"{key}: expected text")
    if "drivers" in profile:
        drivers = profile["drivers"]
        if (not isinstance(drivers, list) or not drivers
                or not all(isinstance(d, str) and NAME.fullmatch(d) for d in drivers)
                or len(set(drivers)) != len(drivers)):
            raise ValueError("drivers: expected a nonempty list of distinct harness names")

    assignments = profile.get("roles")
    if not isinstance(assignments, dict) or not assignments:
        raise ValueError("roles: expected at least one role assignment")
    for name, target in assignments.items():
        key = f"roles.{name}"
        if name not in roles:
            raise ValueError(f"{key}: expected the short name of an enabled role")
        role = roles[name]
        if role.interactive:
            raise ValueError(f"{key}: interactive roles stay with the human")
        if not isinstance(target, dict):
            raise ValueError(f"{key}: expected a table with harness, model and session")
        fields(target, {"harness", "model", "session"}, key + ".")
        harness, model = target.get("harness"), target.get("model")
        if not isinstance(harness, str) or harness not in targets:
            raise ValueError(f"{key}.harness: expected a target with handoff help ({', '.join(targets)})")
        if not isinstance(model, str) or not MODEL.fullmatch(model):
            raise ValueError(f"{key}.model: expected a concrete model ID")
        if target.get("session") not in SESSIONS:
            raise ValueError(f"{key}.session: expected {', '.join(SESSIONS)}")
        if role.session and target["session"] != role.session:
            raise ValueError(f"{key}.session: this role requires {role.session}")


def read_profiles(project, name):
    roles = {role.name.removeprefix("loom-"): role for role in loom.roles(project)}
    attachments = next(flow.files for flow in loom.flows(project) if flow.name == "loom")
    targets = {target: path for target, path in loom.handoff_guides(project).items() if path in attachments}
    profiles = {}
    if name is not None:
        if not NAME.fullmatch(name):
            loom.die(f"invalid profile name {name!r}")
        paths = [DIRECTORY / f"{name}.toml"]
    else:
        try:
            paths = sorted(p for p in DIRECTORY.iterdir() if p.name.endswith(".toml"))
        except FileNotFoundError:
            paths = []
        except OSError as error:
            loom.die(f"{DIRECTORY}: {error}")

    errors = []
    for path in paths:
        try:
            stem = path.name.removesuffix(".toml")
            if not NAME.fullmatch(stem):
                raise ValueError("invalid profile name")
            if path.exists() and not path.is_file():
                raise ValueError("expected a profile file")
            with path.open("rb") as source:
                profile = tomllib.load(source)
            validate(profile, roles, targets)
            profiles[stem] = profile
        except (OSError, ValueError) as error:
            errors.append(f"{path}: {error}")
    if errors:
        loom.die("\n".join(errors))
    return profiles, targets


def describe(name, profile, show_drivers):
    print(name + ("   " + profile["description"] if profile.get("description") else ""))
    if show_drivers:
        print("  drivers ", ", ".join(profile.get("drivers", [])) or "all")
    if "when" in profile:
        print("  when ", profile["when"])


def catalogue(profiles, driver, show_all):
    show_all = show_all or driver == "unknown"
    visible = {name: p for name, p in profiles.items()
               if show_all or "drivers" not in p or driver in p["drivers"]}
    suffix = "" if show_all else "   (./loom profile --all)"
    print(f"{driver}   {len(visible)} of {len(profiles)} profiles{suffix}")
    if not profiles:
        print("No profiles. Ordinary delegation is available.")
    elif not visible:
        print("No profiles visible to this driver. Ask the human to choose from the full list.")
    elif driver == "unknown":
        print("Driver unknown. Showing all profiles. Clarify the driver if it affects the choice.")
    for name, profile in visible.items():
        describe(name, profile, show_all)


def main():
    parser = argparse.ArgumentParser(prog="loom profile", description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("name", nargs="?", help="show every assignment in this profile")
    mode.add_argument("--harness", help="preview another driving harness")
    mode.add_argument("--all", action="store_true", help="show all profiles with their drivers")
    args = parser.parse_args()
    if args.harness is not None and not NAME.fullmatch(args.harness):
        parser.error("--harness expects a harness name")
    profiles, targets = read_profiles(loom.project(), args.name)
    if os.environ["LOOM_POINT"] == "check":
        return
    if not args.name:
        catalogue(profiles, args.harness or loom.detect_harness(), args.all)
        return
    profile = profiles[args.name]
    describe(args.name, profile, True)
    for role, assignment in profile["roles"].items():
        print(f"  {role}   harness={assignment['harness']}   model={assignment['model']}   session={assignment['session']}")
    for harness in sorted({target["harness"] for target in profile["roles"].values()}):
        print(f"  ./loom guide loom {targets[harness]}")


if __name__ == "__main__":
    main()
