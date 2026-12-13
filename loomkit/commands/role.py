"""./loom role / guide: role descriptions and guides."""
from __future__ import annotations

from ..ledger.base import die
from ..ledger.roles import flows, pick, roles


def session_note(role):
    if role.interactive:
        return " [interactive, stays in the human's conversation]"
    return f" [session: {role.session}]" if role.session else ""


def cmd_role(reg, a):
    rs = roles(reg)
    if not a.name:
        for r in rs:
            print(f"  {r.name:<24} {r.description}{session_note(r)}")
        print("\n./loom role <name> outputs the role description. See ./loom guide for handoff.")
        return
    r = pick(rs, a.name, "role", "role")
    print(f"# Role {r.name}{session_note(r)}\n\n> {r.description}\n\n{r.body.rstrip()}")


def cmd_guide(reg, a):
    fs = flows(reg)
    if a.list:
        for x in fs:
            print(f"  {x.name:<24} {x.description[:70]}")
        print("\n./loom guide [name] outputs a guide; without a name, the entry guide loom.")
        return
    f = pick(fs, a.name or "loom", "guide", "guide --list")
    if a.file:
        if a.file not in f.files:
            die(f"{f.name} has no attached file {a.file!r}; it has: {'  '.join(f.files) or 'none'}")
        print(f.files[a.file].decode("utf-8").rstrip())
        return
    print(f"# Guide {f.name}\n\n> {f.description}\n\n{f.body.rstrip()}")
    if f.files:
        print(f"\nAttached files (./loom guide {f.name} <file>): " + "  ".join(f.files))
