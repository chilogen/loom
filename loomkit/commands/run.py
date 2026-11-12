"""./loom run: the driver. Uses ./loom next to find what Agents can do, issues orders one by one to the launch command, and stops when only human work is left.

It has no state of its own: how far things have got is all in the ledger's claims; anyone can run it, many can run at once, and claiming is still the only lock.
It calls no model and doesn't read session content: how an order runs is a launch command in project config (the harness is a swappable executor).
What to do first, and whether to keep going after several rounds without converging, are judgments, not driving: list them for a human.
"""
from __future__ import annotations

import collections
import contextlib
import hashlib
import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

from ..ledger.registry import Registry
from ..ledger.pipeline import Pipeline
from ..ledger.todo import next_groups
from ..ledger.orders import ORDERS_DIR, active, check_token, read_order, short
from ..ledger.roles import roles
from .order import issue, role_config


MAX_ROUNDS = 3        # how many times the same order is dispatched at most this round; if it still doesn't converge, list it for a human


def launch_command(reg: Registry, role: str) -> str:
    """How to run an order: env var LOOM_RUN, else run in loom.toml [roles.<role>], else [run] command. {order} is replaced with the order file."""
    return (os.environ.get("LOOM_RUN", "").strip() or str(role_config(reg, role).get("run", "")).strip()
            or str(reg.config.get("run", {}).get("command", "")).strip())


def survey(reg: Registry, pl: Pipeline):
    """Split to-dos into three piles: dispatchable [(ID, role, taking over)], needing a human present [(title, [lines])] (role declared interactive),
    and those with no declared role (already being done, waiting on dependencies)."""
    known = {short(r.name): r for r in roles(reg)}
    can, need_human, under_way = [], [], []
    for who in (w for w in reg.who if w != "human"):
        for g in next_groups(reg, pl, who):
            r = known.get(g.role)
            if not r:
                under_way.append(g)
                continue
            if r.interactive:
                need_human.append((g.title, [t for _, t in g.items]))
                continue
            for id_, _ in g.items:
                if id_ and (id_, g.role) not in [(c[0], c[1]) for c in can]:
                    can.append((id_, g.role, g.takeover or active(read_order(reg, id_, g.role))))
    return can, need_human, under_way


def ledger_state(root: Path) -> str:
    """What the ledger looks like right now: its commit if there is a ledger, otherwise the content of deliverable and order files."""
    reg = Registry(root)
    reg.ledger.refresh()
    if reg.ledger.enabled:
        return reg.ledger.head()
    h = hashlib.sha256()
    for d in sorted({k["dir"] for k in reg.kinds.values()} | {ORDERS_DIR}):
        for f in sorted((reg.ledger_root / d).glob("*")) if (reg.ledger_root / d).is_dir() else []:
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


def execute(reg: Registry, order: dict, cmd: str) -> int:
    with tempfile.NamedTemporaryFile("w", suffix=".json", prefix=f"loom-order-{order['id']}-", delete=False,
                                     encoding="utf-8") as f:
        json.dump(order, f, ensure_ascii=False, indent=2)
    try:
        env = dict(os.environ, LOOM_ORDER=order["token"], LOOM_ORDER_FILE=f.name)
        return subprocess.run(cmd.replace("{order}", shlex.quote(f.name)), shell=True, cwd=reg.root, env=env).returncode
    finally:
        os.unlink(f.name)


def cmd_run(reg: Registry, a) -> int:
    root = reg.root
    rounds: collections.Counter = collections.Counter()
    quiet: dict[tuple[str, str], str] = {}        # orders not dispatched again this round → reason (for a human to look at)
    busy: dict[tuple[str, str], str] = {}         # being done elsewhere
    sent, stopped = 0, ""
    while True:
        reg = Registry(root)
        reg.ledger.before_write = lambda: check_token(reg)   # noqa: B023
        reg.ledger.refresh()
        pl = Pipeline(reg)
        can, need_human, under_way = survey(reg, pl)
        todo = [c for c in can if (c[0], c[1]) not in quiet and (c[0], c[1]) not in busy]
        if not todo:
            break
        id_, role, takeover = todo[0]
        cmd = launch_command(reg, role)
        if not cmd:
            stopped = (f"there are dispatchable orders ({id_} → {role}), but no launch command is configured: write [run] command = \"<launch command> {{order}}\" in loom.toml"
                       "({order} is replaced with the path of the order file), or set env var LOOM_RUN")
            break
        reg.ledger.command = {"argv": ["order", id_, "--as", role, *(["--takeover"] if takeover else [])]}
        try:
            with contextlib.redirect_stdout(sys.stderr):
                order = reg.ledger.write(lambda: issue(reg, id_, role, takeover), "order", id_, f"order {short(role)}")  # noqa: B023
        except SystemExit as x:                   # can't take it: another driver or session already took it; claiming is the only lock
            busy[(id_, role)] = str(x.code).removeprefix("loom: ")
            continue
        print(f"→ {id_} handed to {role}", flush=True)
        before = ledger_state(root)
        code = execute(reg, order, cmd)
        sent += 1
        rounds[(id_, role)] += 1
        if ledger_state(root) == before:
            quiet[(id_, role)] = "the ledger didn't change at all after running" + (f" (launch command exit code {code})" if code else "")
        elif rounds[(id_, role)] >= MAX_ROUNDS:
            quiet[(id_, role)] = f"dispatched {MAX_ROUNDS} times this round without converging; whether to carry on is your call"
    if stopped:
        print((f"Dispatched {sent} orders.\n" if sent else "") + stopped)
        return 1
    print(f"Dispatched {sent} orders." if sent else "No orders to dispatch.")
    for g in under_way:                          # already claimed, being done or waited on: no need to dispatch or for a human to decide
        print(f"■ {g.title} ({len(g.items)})")
        print("\n".join(t for _, t in g.items))
    if busy:
        print(f"■ Being done elsewhere ({len(busy)})")
        print("\n".join(f"  {i} → {r}: {why}" for (i, r), why in busy.items()))
    human = next_groups(reg, pl, "human")
    if not (human or need_human or quiet):
        print("Nothing waiting on a human." if not busy else "")
        return 0
    print("only things waiting on a human remain:")
    for g in human:
        print(f"■ {g.title} ({len(g.items)})")
        print("\n".join(t for _, t in g.items))
    for title, items in need_human:
        print(f"■ To do together with a human, not dispatched by the driver — {title} ({len(items)})")
        print("\n".join(items))
    if quiet:
        print(f"■ Orders dispatched but not done ({len(quiet)})")
        print("\n".join(f"  {i} → {r}: {why}" for (i, r), why in quiet.items()))
    return 0
