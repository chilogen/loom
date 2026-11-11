#!/usr/bin/env python3
"""Loom — a human-AI game development framework where one thread runs through three loops (depends only on the Python 3.11+ standard library).

Deliverables
  loom next [human|ideation|production|playtest]   who should do what next; next human --json: judgment cards waiting on a human (what to judge, basis, options)
  loom run                              the driver: dispatches orders one by one per next to the launch command (loom.toml [run] command or LOOM_RUN, {order} = the order file),
                                        Stops and lists what's left when only human work remains; it has no state of its own, doesn't live in any conversation, and anyone can run it
  loom open [--port N] [--no-browser] [--stop]     the human's entry: a local page with what waits on you at the top; clicking an option posts it (the ledger records "by hand")
  loom new <kind> "<title>" [--from ID[#entry] ...] [--slug s] [--set k=v ...]
  loom show <ID>[#section|#entry]           the whole document + chains; #spec, #spec.ac, #AC-2 take just one block (tasks inline their thread's spec slice)
  loom set <ID> k=v [k=v ...]          status transitions first check entry conditions and human gates, then run module hooks
  loom add <ID> [<entry> k=v ...]        append entries (FB-n, Q-n, AC-n, tuning log…): numbering, dates and format handled by the script
  loom resolve <ID>#<entry> ["destination"]     check an entry / write → destination; new --from BUILD-1#FB-2 writes it back automatically
  loom export [ID ...] [--schema]       deliverable → block tree JSON (blocks by anchor, for the UI)
  loom report "<symptom>" [--said-by <human> --suggest to-fix|"new thread"|ignore] [--build ID] [--at <commit>]
                                        Change requests that don't come from the spec (bugs, small changes, infrastructure, problems you run into) are always recorded as feedback first
  loom history <ID> | --since <date>    timeline: ledger commits + code commits (read-only)
  loom checkpoint                       session wrap-up: list the deliverables written this time and the reconciliation list, and record a mark on the ledger
  loom claim <ID> --as <agent> [--takeover]   --takeover: take over a claim suspected interrupted (see ./loom next production)
  loom order <ID> --as <role> [--takeover]    take an order (JSON): role description, context, where it may write, model tier, the token for posting;
                                        After that, prefix each write command with LOOM_ORDER=<token>. Taking an order is claiming; --takeover issues a new token, and the old one lapses
  loom snag send <SNAG-ID>              hand a framework snag to upstream Loom (opens an issue when upstream is on GitHub; the human decides)
  loom board [--write]
  loom check

shared ledger (a separate branch holding the pipeline deliverables, see core/docs/40-branches.md)
  loom setup                            initialize the local environment: ledger + each module's setup hook
  loom ledger init|sync|status|path

Roles and guides (usable by any harness; Claude Code also has .claude/agents and /loom)
  loom role [name]                      role description: handing to a role = opening a new Agent session with only the role description and ID
  loom guide [name [file]] [--list]     guides; without a name, the entry guide (/loom in Claude Code)

Capability modules
  loom modules                          list available/enabled modules
  loom enable <module> / disable <module>
  loom hook <point> [--id ID]           fire a hook point by hand
  loom sync [--check]                   assemble AGENTS.md, the rules pack, and the generated files of the adapters chosen in loom.toml harnesses

Creating and upgrading
  loom init <dir>                      generate a game repository (run by the installed loom command)
  loom upgrade [--source URL|PATH] [--ref REF] [--dry-run] [--force]
  loom version
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import datetime as _dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("Loom needs Python 3.11+ (it uses the standard library's tomllib)")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from loomkit.base import *  # noqa: E402,F401,F403
from loomkit.document import *  # noqa: E402,F401,F403
from loomkit.entries import *  # noqa: E402,F401,F403
from loomkit.registry import *  # noqa: E402,F401,F403
from loomkit.pipeline import *  # noqa: E402,F401,F403
from loomkit.deliverables import *  # noqa: E402,F401,F403
from loomkit.export import *  # noqa: E402,F401,F403
from loomkit.check import *  # noqa: E402,F401,F403
from loomkit.fixes import *  # noqa: E402,F401,F403
from loomkit.session import *  # noqa: E402,F401,F403
from loomkit.harness import cmd_role, cmd_guide  # noqa: E402
from loomkit.orders import cmd_order, check_token  # noqa: E402
from loomkit.judgments import cmd_next  # noqa: E402
from loomkit.page import cmd_open  # noqa: E402
from loomkit.run import cmd_run  # noqa: E402
from loomkit.assembly import *  # noqa: E402,F401,F403
from loomkit.upgrade import *  # noqa: E402,F401,F403
from loomkit.init import *  # noqa: E402,F401,F403


# ====================================================================== main
def main(argv=None):
    delegate_to_project(sys.argv[1:] if argv is None else argv)
    p = argparse.ArgumentParser(prog="loom", description="Loom — a three-loop human-AI game development framework",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("--root", default=str(DEFAULT_ROOT), help="project root directory")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="create a deliverable")
    s.add_argument("kind")
    s.add_argument("title")
    s.add_argument("--from", dest="from_", nargs="+", metavar="ID")
    s.add_argument("--slug")
    s.add_argument("--set", nargs="+", metavar="K=V")
    s = sub.add_parser("show", help="show a deliverable and its chains")
    s.add_argument("id")
    s = sub.add_parser("set", help="change fields/status")
    s.add_argument("id")
    s.add_argument("pairs", nargs="+", metavar="K=V")
    s = sub.add_parser("add", help="append an entry to a deliverable (numbering, dates and format handled by the script)")
    s.add_argument("id")
    s.add_argument("entry", nargs="?", help="entry name; omitted lists the entries available for this deliverable")
    s.add_argument("pairs", nargs="*", metavar="K=V")
    s = sub.add_parser("resolve", help="resolve an entry: check it, or write → destination")
    s.add_argument("ref", metavar="ID#entry")
    s.add_argument("route", nargs="?", help="destination / answer")
    s = sub.add_parser("export", help="deliverable → block tree JSON (for the UI)")
    s.add_argument("ids", nargs="*", metavar="ID")
    s.add_argument("--schema", action="store_true", help="export kinds, anchors and entry formats")
    s.add_argument("--compact", action="store_true")
    s = sub.add_parser("snag", help="framework snags (SNAG): send hands one to upstream Loom")
    s.add_argument("action", choices=["send"])
    s.add_argument("id")
    s = sub.add_parser("report", help="record a problem or change request as feedback (FB), attached to a build")
    s.add_argument("text", metavar="symptom")
    s.add_argument("--by", help="who found it (default: LOOM_AGENT or the git user)")
    s.add_argument("--said-by", metavar="human", help="asked for by a human in person: triaged on the spot, destination given with --suggest")
    s.add_argument("--suggest", help="to-fix / new thread / ignore (criteria in the command output)")
    s.add_argument("--why", help="why this destination")
    s.add_argument("--severity", default="minor", choices=["critical", "major", "minor"])
    s.add_argument("--build", metavar="BUILD-ID", help="which build it was seen on (default: the latest)")
    s.add_argument("--at", metavar="commit", help="what you saw isn't a build (running main locally, in development): record the commit")
    s = sub.add_parser("history", help="timeline (read-only)")
    s.add_argument("id", nargs="?")
    s.add_argument("--since", metavar="YYYY-MM-DD")
    sub.add_parser("checkpoint", help="end-of-session reconciliation")
    s = sub.add_parser("role", help="role descriptions")
    s.add_argument("name", nargs="?")
    s = sub.add_parser("guide", help="guides (the entry guide is /loom in Claude Code)")
    s.add_argument("name", nargs="?")
    s.add_argument("file", nargs="?", help="a file attached to the guide")
    s.add_argument("--list", action="store_true")
    s = sub.add_parser("claim", help="claim a task")
    s.add_argument("id")
    s.add_argument("--as", dest="as_", required=True)
    s.add_argument("--takeover", action="store_true", help="take over a claim suspected interrupted (quiet for longer than stale_after_hours)")
    s.add_argument("--force", action="store_true")
    s = sub.add_parser("order", help="take an order: one role, one ID, one claim")
    s.add_argument("id")
    s.add_argument("--as", dest="as_", required=True, metavar="role")
    s.add_argument("--takeover", action="store_true", help="take over an order suspected interrupted; the old token lapses with it")
    sub.add_parser("run", help="the driver: dispatch orders Agents can do one by one to the launch command, stopping when only human work is left")
    s = sub.add_parser("next", help="who should do what next")
    s.add_argument("who", nargs="?", default="", choices=["", "human", *LOOP_NAMES])
    s.add_argument("--json", action="store_true", help="judgment cards waiting on a human (./loom next human --json)")
    s = sub.add_parser("open", help="open the human's entry: a local page with the judgments waiting on you at the top")
    s.add_argument("--port", type=int, default=7420, help="0 = random port")
    s.add_argument("--no-browser", action="store_true")
    s.add_argument("--print-port", action="store_true", help="only print the port (the server stays in the background)")
    s.add_argument("--stop", action="store_true")
    s.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    s = sub.add_parser("board", help="global board")
    s.add_argument("--write", action="store_true")
    sub.add_parser("check", help="validate deliverables, gates, chains and module rules")

    sub.add_parser("modules", help="list modules")
    s = sub.add_parser("enable", help="enable an upstream module")
    s.add_argument("name")
    s = sub.add_parser("disable", help="disable a module")
    s.add_argument("name")
    s = sub.add_parser("hook", help="fire a hook point by hand")
    s.add_argument("point")
    s.add_argument("--id")
    s = sub.add_parser("sync", help="assemble generated files")
    s.add_argument("--check", action="store_true")

    s = sub.add_parser("init", help="generate a game repository")
    s.add_argument("dir")
    s = sub.add_parser("upgrade", help="upgrade .loom/ from the upstream framework repository")
    s.add_argument("--source")
    s.add_argument("--ref")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--force", action="store_true")
    sub.add_parser("version", help="version info")
    sub.add_parser("setup", help="initialize the local environment (ledger + module setup hooks)")
    s = sub.add_parser("ledger", help="shared ledger")
    s.add_argument("action", choices=["init", "sync", "status", "path"])

    # Commands provided by modules: loom <name> ...
    argv = sys.argv[1:] if argv is None else argv
    root, rest = str(DEFAULT_ROOT), list(argv)
    if len(rest) >= 2 and rest[0] == "--root":
        root, rest = rest[1], rest[2:]
    builtins = {a for a in sub.choices}
    r = Path(root).resolve()
    module_cmds = {n: c for n, c in Registry(r).commands.items() if n not in builtins}
    if shown := [(n, c) for n, c in module_cmds.items() if not c.get("hidden")]:
        p.epilog += "\nModule commands (./loom <command> -h for usage)\n" + "".join(
            f"  loom {n:<12} {c.get('description', '')}\n" for n, c in shown)
    if rest and rest[0] in module_cmds:
        c = module_cmds[rest[0]]
        if set(rest[1:]) & {"-h", "--help"}:
            print(f"loom {rest[0]} (module {c['module'].name}): {c.get('description', '')}")
            sys.exit(0)
        sys.exit(run_module_command(r, rest[0], rest[1:]))
    a = p.parse_args(argv)
    reg = Registry(Path(a.root).resolve())
    reg.ledger.before_write = lambda: check_token(reg)
    fn = globals()[f"cmd_{a.cmd}"]
    sys.exit(fn(reg, a) or 0)


if __name__ == "__main__":
    main()
