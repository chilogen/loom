#!/usr/bin/env python3
"""Loom — only what is posted counts: humans inject judgment, Agents do the work, and both post through ./loom (depends only on the Python 3.11+ standard library).

What the ledger is about (which deliverables, gates, roles, loops) is declared by enabled modules; below are the commands present under any practice, with module commands listed last.

Deliverables
  loom next [who]                        who should do what next (who = human or a loop a module declares); next human --json: judgment cards waiting on a human (what to judge, basis, options)
  loom open [--port N] [--no-browser] [--stop]     the human's entry: a local page with what waits on you at the top; clicking an option posts it (the ledger records "by hand")
  loom new <kind> "<title>" [--from ID[#entry] ...] [--slug s] [--set k=v ...]
  loom show <ID> [<name> ...]              without names: front matter, the parts that can be named (where each lives, whether it holds anything), chains;
                                        with names (section anchor or heading, entry ID, context): those parts, each under its stored heading, in the order named
  loom set <ID> k=v [k=v ...]          status transitions first check entry conditions and human gates, then run module hooks; before a terminal status, entries must be resolved or have a destination;
                                        the status that merges (done, fixed) is run in the deliverable's workspace: one completion at a time accepts, lands and registers, others wait;
                                        priority=high|mid|low (what goes first) is set only by humans; next sorts by it
  loom add <ID> [<entry> k=v ...]        append entries: numbering, dates and format handled by the script; without an entry name, list the entries available for this kind of deliverable
  loom write <ID> <section> < content           replace a whole section of free text (design, scenarios, body) with what stdin gives; the section is an anchor or heading
  loom resolve <ID>#<entry> ["destination"]     check an entry / write → destination; new --from <ID>#<entry> writes it back automatically
  loom batch < ops.json                         apply multiple add/write/set/resolve operations (JSON array or NDJSON on stdin) in one atomic ledger commit and push
  loom enter <ID> [--abort]             locate or create the deliverable's workspace (kinds that declare merge; default ../<project>_worktree/<ID>/) and rebase its branch
                                        onto main there; prints the path, never switches the caller's checkout. Every git step is loom's; re-running it carries on
                                        after conflicts are resolved; --abort restores the branch
  loom export [ID ...] [--schema]       deliverable → block tree JSON (blocks by anchor, for the UI)
  loom history <ID> | --since <date> | --event <event> | --by <person>
                                        timeline: ledger commits + code commits (read-only); filter across deliverables by event and by person; consecutive entries of the same kind folded into one line
  loom trace <path>[:<start>-<end>] ...   list what landed in paths or current main line ranges, oldest first (read-only)
  loom checkpoint                       session wrap-up (read-only): list the deliverables this session wrote and where each kind of decision is written back
  loom claim <ID> --as <agent> [--takeover]   --takeover: take over a claim suspected interrupted
  loom order <ID> --as <role> [--takeover]    take an order (JSON): role description, context, where it may write, model tier, the token for posting, and the workspace
                                        to continue in (prepared like enter; your own checkout is left alone);
                                        After that, prefix each write command with LOOM_ORDER=<token>. Taking an order is claiming; --takeover issues a new token, and the old one lapses
  loom about [word ...]                    weighted search of the canonical ledger; omitted = which concepts are in use
  loom board [--write]
  loom check

shared ledger (a history under refs/loom/ in git, written only by ./loom; .ledger/ is a read-only snapshot for humans to browse)
  loom setup                            initialize the local environment: ledger + each module's setup hook
  loom ledger init|sync|status|path|snapshot    snapshot: re-export the .ledger/ snapshot

Roles and guides (usable by any harness; Claude Code also has .claude/agents and /loom)
  loom role [name]                      role description and session policy (see loom guide for handoff)
  loom guide [name [file]] [--list]     guides; without a name, the entry guide (/loom in Claude Code)

Capability modules
  loom modules                          list available/enabled modules
  loom enable <module> / disable <module>
  loom hook <point> [--id ID]           fire a hook point by hand
  loom sync [--check]                   assemble AGENTS.md, the rules pack, ./loom, and the generated files of the adapters chosen in loom.toml harnesses

Creating and upgrading
  loom init <dir> [--practice <practice>] [--with <module>] [--without <module>]  generate a project, showing the practice's relevant capabilities and applying its recommendations
  loom init --practice <practice> --list-capabilities  inspect that catalog without creating a project
  loom release <version> [<commit>] [--dry-run]   tag a commit on main (main's tip by default) as a version, once every module's release condition accepts it
  loom upgrade [--source URL|PATH] [--ref REF] [--dry-run]   change the lock: make the project use another engine version (default: the source's newest version)
  loom upgrade [--ref version] [--name version]    when the lock says latest (the framework repository itself): cut a new version on the current commit; --ref with an existing version = rollback
  loom version                          which engine version is in use (loom.lock: source, version, commit) and which modules are enabled
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Implementation of each built-in command: main finds it by cmd_<command-name>, all in loomkit/commands/
from loomkit.commands.about import cmd_about  # noqa: E402,F401
from loomkit.commands.batch import cmd_batch  # noqa: E402,F401
from loomkit.commands.board import cmd_board  # noqa: E402,F401
from loomkit.commands.check import cmd_check  # noqa: E402,F401
from loomkit.commands.checkpoint import cmd_checkpoint  # noqa: E402,F401
from loomkit.commands.claim import cmd_claim  # noqa: E402,F401
from loomkit.commands.enter import cmd_enter  # noqa: E402,F401
from loomkit.commands.edit import cmd_add, cmd_resolve, cmd_set, cmd_write  # noqa: E402,F401
from loomkit.commands.export import cmd_export  # noqa: E402,F401
from loomkit.commands.history import cmd_history  # noqa: E402,F401
from loomkit.commands.init import cmd_init, delegate_to_project  # noqa: E402,F401
from loomkit.commands.ledger import cmd_ledger  # noqa: E402,F401
from loomkit.commands.module_command import run_module_command  # noqa: E402
from loomkit.commands.modules import cmd_disable, cmd_enable, cmd_hook, cmd_modules  # noqa: E402,F401
from loomkit.commands.new import cmd_new  # noqa: E402,F401
from loomkit.commands.next import cmd_next  # noqa: E402,F401
from loomkit.commands.open import cmd_open  # noqa: E402,F401
from loomkit.commands.order import cmd_order  # noqa: E402,F401
from loomkit.commands.release import cmd_release  # noqa: E402,F401
from loomkit.commands.role import cmd_guide, cmd_role  # noqa: E402,F401
from loomkit.commands.setup import cmd_setup  # noqa: E402,F401
from loomkit.commands.show import cmd_show  # noqa: E402,F401
from loomkit.commands.sync import cmd_sync  # noqa: E402,F401
from loomkit.commands.upgrade import cmd_upgrade  # noqa: E402,F401
from loomkit.commands.trace import cmd_trace  # noqa: E402,F401
from loomkit.commands.version import cmd_version  # noqa: E402,F401
from loomkit.ledger.base import DEFAULT_ROOT  # noqa: E402
from loomkit.ledger.orders import check_token  # noqa: E402

# The only names module code (hooks, commands, script judgments of rules) can use after `import loom` are these and project() below
from loomkit.assembly.guard import guard_main  # noqa: E402,F401
from loomkit.commands.new import create  # noqa: E402,F401
from loomkit.ledger.base import die, git, is_git, read_lock, today, write_gitignore_block  # noqa: E402,F401
from loomkit.ledger.branch import actor  # noqa: E402,F401
from loomkit.ledger.claim import idle_text, last_activity, stale_after  # noqa: E402,F401
from loomkit.ledger.document import has_content, load_doc, parse_blocks, save_doc, strip_comments  # noqa: E402,F401
from loomkit.ledger.gates import filled, outdated  # noqa: E402,F401
from loomkit.ledger.entries import ID_LIKE_RE, entry_add, entry_items, entry_resolve, template_blocks  # noqa: E402,F401
from loomkit.ledger.harness import handoff_guides  # noqa: E402,F401
from loomkit.ledger.identity import detect_harness  # noqa: E402,F401
from loomkit.ledger.roles import flows, roles  # noqa: E402,F401
from loomkit.ledger.merge import pointers  # noqa: E402,F401
from loomkit.ledger.pipeline import Pipeline  # noqa: E402,F401
from loomkit.ledger.registry import Registry  # noqa: E402
from loomkit.ledger.release import trunk_of  # noqa: E402,F401
from loomkit.ledger.todo import fmt, row  # noqa: E402,F401
from loomkit.ledger.work import record  # noqa: E402,F401


def project(root=None) -> Registry:
    """Module code gets the current project: defaults to LOOM_ROOT while hooks and module commands run. Ledger writes through it check order tokens just like built-in commands."""
    reg = Registry(Path(root or os.environ["LOOM_ROOT"]).resolve())
    reg.ledger.before_write = lambda: check_token(reg)
    return reg


# ====================================================================== main
def main(argv=None):
    delegate_to_project(sys.argv[1:] if argv is None else argv)
    p = argparse.ArgumentParser(prog="loom", description="Loom — only what is posted counts",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("--root", default=str(DEFAULT_ROOT), help="project root directory")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="create a deliverable")
    s.add_argument("kind")
    s.add_argument("title")
    s.add_argument("--from", dest="from_", nargs="+", metavar="ID")
    s.add_argument("--slug")
    s.add_argument("--set", nargs="+", action="extend", metavar="K=V")
    s = sub.add_parser("show", help="a deliverable's overview, or the parts named")
    s.add_argument("id")
    s.add_argument("names", nargs="*", metavar="name", help="parts to print: section anchor or heading, entry ID, context")
    s = sub.add_parser("set", help="change fields/status")
    s.add_argument("id")
    s.add_argument("pairs", nargs="+", metavar="K=V")
    s = sub.add_parser("add", help="append an entry to a deliverable (numbering, dates and format handled by the script)")
    s.add_argument("id")
    s.add_argument("entry", nargs="?", help="entry name; omitted lists the entries available for this deliverable")
    s.add_argument("pairs", nargs="*", metavar="K=V")
    s = sub.add_parser("write", help="write a whole section of free text (design, scenarios, body): content from stdin")
    s.add_argument("id")
    s.add_argument("section", metavar="section", help="anchor (design) or heading (Design)")
    s = sub.add_parser("resolve", help="resolve an entry: check it, or write → destination")
    s.add_argument("ref", metavar="ID#entry")
    s.add_argument("route", nargs="?", help="destination / answer")
    sub.add_parser("batch", help="apply multiple add/write/set/resolve operations (JSON array or NDJSON on stdin) in one atomic transaction")
    s = sub.add_parser("enter", help="locate or create a deliverable's workspace and bring its branch up to date with main")
    s.add_argument("id")
    s.add_argument("--abort", action="store_true", help="give up a rebase stopped on conflicts: the workspace's branch is restored")
    s = sub.add_parser("export", help="deliverable → block tree JSON (for the UI)")
    s.add_argument("ids", nargs="*", metavar="ID")
    s.add_argument("--schema", action="store_true", help="export kinds, anchors and entry formats")
    s.add_argument("--compact", action="store_true")
    s = sub.add_parser("history", help="timeline (read-only)")
    s.add_argument("id", nargs="?")
    s.add_argument("--since", metavar="YYYY-MM-DD")
    s.add_argument("--event", metavar="event", help="only this kind of ledger event: new status claim order gate entry section field merge …")
    s.add_argument("--by", metavar="person", help="only ledger writes this person made or judged")
    s = sub.add_parser("trace", help="list deliverables that changed paths on main, optionally path:start-end")
    s.add_argument("paths", nargs="+", metavar="path[:start-end]")
    sub.add_parser("checkpoint", help="end-of-session reconciliation")
    s = sub.add_parser("role", help="role descriptions")
    s.add_argument("name", nargs="?")
    s = sub.add_parser("guide", help="guides (the entry guide is /loom in Claude Code)")
    s.add_argument("name", nargs="?")
    s.add_argument("file", nargs="?", help="a file attached to the guide")
    s.add_argument("--list", action="store_true")
    s = sub.add_parser("claim", help="claim a deliverable")
    s.add_argument("id")
    s.add_argument("--as", dest="as_", required=True)
    s.add_argument("--takeover", action="store_true", help="take over a claim suspected interrupted (quiet for longer than stale_after_hours)")
    s.add_argument("--force", action="store_true")
    s = sub.add_parser("order", help="take an order: one role, one ID, one claim")
    s.add_argument("id")
    s.add_argument("--as", dest="as_", required=True, metavar="role")
    s.add_argument("--takeover", action="store_true", help="take over an order suspected interrupted; the old token lapses with it")
    s = sub.add_parser("next", help="who should do what next")
    s.add_argument("who", nargs="?", default="", metavar="who", help="human, or a loop a module declares; omitted = all")
    s.add_argument("--json", action="store_true", help="judgment cards waiting on a human (./loom next human --json)")
    s = sub.add_parser("about", help="search deliverables; omitted = list concepts")
    s.add_argument("concept", nargs="*", metavar="word", help="one or more search words; omitted = list concepts")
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

    s = sub.add_parser("init", help="generate a project")
    s.add_argument("dir", nargs="?")
    s.add_argument("--practice", default="game-dev", metavar="practice", help="an upstream module's name, or a module directory (becomes the new project's own extension); defaults to game-dev, dev for making games")
    s.add_argument("--with", dest="with_", action="append", default=[], metavar="module", help="enable a relevant optional capability (repeatable)")
    s.add_argument("--without", action="append", default=[], metavar="module", help="leave a relevant optional capability disabled (repeatable)")
    s.add_argument("--list-capabilities", action="store_true", help="show the practice's capability catalog without creating a project")
    s = sub.add_parser("upgrade", help="switch engine version: change the lock, or (when the lock says latest) cut a new version")
    s.add_argument("--source", help="where the engine comes from (default: what the lock records)")
    s.add_argument("--ref", help="version, branch or commit (default: the source's newest version); when the lock says latest, giving an existing version = rolling back to it")
    s.add_argument("--name", help="when the lock says latest: the new version's name (default: the latest version with its last number plus one)")
    s.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("release", help="tag a commit on main as a version, once every module's release condition accepts it")
    s.add_argument("version")
    s.add_argument("commit", nargs="?", help="default: main's tip")
    s.add_argument("--dry-run", action="store_true")
    sub.add_parser("version", help="version info")
    sub.add_parser("setup", help="initialize the local environment (ledger + module setup hooks)")
    s = sub.add_parser("ledger", help="shared ledger")
    s.add_argument("action", choices=["init", "sync", "status", "path", "snapshot"])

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
    os.environ["LOOM_COMMAND"] = json.dumps({"argv": rest})   # the command that produced this write: recorded in the ledger commit, used to replay after being offline
    if rest and rest[0] in module_cmds:
        sys.exit(run_module_command(r, rest[0], rest[1:]))
    a = p.parse_args(argv)
    reg = project(a.root)
    fn = globals()[f"cmd_{a.cmd}"]
    sys.exit(fn(reg, a) or 0)


if __name__ == "__main__":
    main()
