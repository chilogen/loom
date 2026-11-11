"""Deliverable set: loading, status transitions and entry conditions, deriving chains and to-dos."""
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

import hashlib
import time as _time

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .entries import *  # noqa: F401,F403
from .registry import *  # noqa: F401,F403


class Pipeline:
    def __init__(self, reg: Registry):
        self.reg = reg
        self.root = reg.ledger_root     # where deliverables live (ledger or workspace)
        self.work = reg.root            # code workspace
        self.docs: dict[str, Doc] = {}
        self.bad: list[tuple[Path, str]] = []
        for kind, k in reg.kinds.items():
            d = self.root / k["dir"]
            if not d.is_dir():
                continue
            for p in sorted(d.glob(f"{k['prefix']}-*.md")):
                doc = load_doc(p, kind)
                if not doc.meta:
                    self.bad.append((p, "missing frontmatter"))
                elif doc.id in self.docs:
                    self.bad.append((p, f"duplicate ID: {doc.id}"))
                else:
                    self.docs[doc.id] = doc

    def get(self, id_: str) -> Doc:
        if id_ not in self.docs:
            die(f"{id_} not found")
        return self.docs[id_]

    def of(self, kind: str, *statuses: str) -> list[Doc]:
        return [d for d in self.docs.values() if d.kind == kind and (not statuses or d.status in statuses)]

    def downstream(self, id_: str) -> list[Doc]:
        return [d for d in self.docs.values()
                if id_ in d.lst("from") or id_ in d.lst("depends_on") or id_ in d.lst("resolved_by")]

    def next_id(self, kind: str) -> str:
        k = self.reg.kinds[kind]
        n = 0
        d = self.root / k["dir"]
        if d.is_dir():
            for p in d.glob(f"{k['prefix']}-*"):
                m = re.match(rf"{k['prefix']}-(\d{{4}})", p.name)
                if m:
                    n = max(n, int(m.group(1)))
        return f"{k['prefix']}-{n + 1:04d}"

    def rel(self, p: Path) -> str:
        return os.path.relpath(p, self.work)

    def pending_deps(self, d: Doc) -> list[str]:
        return [x for x in d.lst("depends_on") if x not in self.docs or self.docs[x].status != "done"]

    def entry_problems(self, doc: Doc, status: str, live=True) -> list[str]:
        """Conditions for entering status (required fields, human gate fields, required sections, open questions cleared).
        With live=False (check re-checking documents already in that status), conditions that only hold at the moment of transition are skipped: after triage, a build can still receive new problem reports."""
        k = self.reg.kinds[doc.kind]
        out = [f"needs field {f}" for f in k["required"].get(status, []) if not doc.meta.get(f)]
        out += [f"{g}: a human must fill in {f} (with the human's explicit authorization: LOOM_GATE_BY=<human> ./loom set {doc.id} {f}=<human> …)"
                for f, g in self.reg.gate_fields(doc.kind, status) if not doc.meta.get(f)]
        out += [f"needs '## {self.title_of(doc.kind, s)}' written first" for s in k["required_sections"].get(status, [])
                if not has_content(doc.section(s))]
        if status in k["no_open_questions"] and doc.open_questions():
            out.append(f"{len(doc.open_questions())} open questions still unanswered")
        if doc.kind == "task" and status in ("review", "done"):  # core: every FB of a fix task needs a repro, root cause, and before/after evidence
            out += fix_problems(self, doc)
        if live and doc.kind == "build" and status == "triaged":  # core: every FB needs a destination
            out += [f"this FB has no destination yet (./loom resolve {doc.id}#FB-n \"<destination>\", or end the line with → TASK-… / → THREAD-… / → ignore: reason): {l.strip()[:40]}"
                    for l in strip_comments(doc.section("@feedback")).splitlines()
                    if re.match(r"^\s*-\s*FB-\d+", l) and "→" not in l]
        return out

    def title_of(self, kind: str, name: str) -> str:
        """"@spec" → the heading in the template ("Spec"), for hints; returned unchanged if not an anchor."""
        if not name.startswith("@"):
            return name
        return next((b.title for b in template_blocks(self.reg, kind) if b.anchor == name[1:]), name)

    def transition(self, doc: Doc, updates: dict):
        """Change fields; if the status changes, check entry conditions first, then run the <kind>:<status> hook; refuse if either fails."""
        new_status = updates.get("status")
        changed = new_status is not None and new_status != doc.status
        updates["updated"] = today()
        if new_status is not None and new_status != doc.status:
            if new_status not in self.reg.kinds[doc.kind]["statuses"]:
                die(f"valid statuses of {doc.kind}: {' '.join(self.reg.kinds[doc.kind]['statuses'])}")
            # Write the other fields first so checks and hooks see the full proposed state; on refusal only the status stays unchanged
            save_doc(doc, {k: v for k, v in updates.items() if k != "status"})
            if problems := self.entry_problems(doc, new_status):
                die(f"{doc.id} → {new_status} refused (other fields saved):\n" + "\n".join("  - " + p for p in problems))
            fails = self.reg.run_hooks(f"{doc.kind}:{new_status}", doc)
            if fails:
                die(f"{doc.id} → {new_status} refused by hooks (other fields saved):\n" + "\n".join("  " + f for f in fails))
        target = new_status if new_status is not None else doc.status
        for g in self.reg.gates:                         # passing a gate: record the digest of the basis seen then; the approval only holds for this version
            if g["kind"] == doc.kind and g.get("basis") and target in g.get("to", []) \
                    and (target != doc.status or any(f in updates for f in g.get("fields", []))):
                updates["basis_digest"] = basis_digest(doc, g)
        save_doc(doc, updates)
        if changed:                                      # status changed: all orders on this deliverable end
            from .orders import close_orders
            close_orders(self.reg, doc.id)


def basis_digest(doc: Doc, gate: dict) -> str:
    """Digest of the current content of the gate's basis ([[gates]] basis anchors)."""
    text = "\n".join(l.rstrip() for a in gate["basis"] for l in doc.section(a).splitlines() if l.strip())
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def outdated(reg: Registry, doc: Doc) -> "dict | None":
    """The basis changed after approval: return that gate. Computed, not written into status; deliverables without a digest don't count."""
    seen = str(doc.meta.get("basis_digest") or "")
    for g in reg.gates:
        if seen and g["kind"] == doc.kind and g.get("basis") and doc.status in g.get("to", []) \
                and seen != basis_digest(doc, g):
            return g
    return None


def held(pl: "Pipeline") -> set[str]:
    """Deliverables that must not move forward: those whose approval has expired, and those that have them in their basis (from)."""
    out = {d.id for d in pl.docs.values() if outdated(pl.reg, d)}
    grew = bool(out)
    while grew:
        more = {d.id for d in pl.docs.values() if d.id not in out and out & set(d.lst("from"))}
        out, grew = out | more, bool(more)
    return out


@dataclass
class Todo:
    """A group of to-dos. items are (deliverable ID, one line for humans); role is the role it should go to (short name; empty = not an Agent's job)."""
    title: str
    items: list
    role: str = ""
    takeover: bool = False        # this group is claims suspected interrupted: take over when dispatching orders
    gate: str = ""                # which gate this group comes from (gate ID): each of its items has a judgment card


def row(d: Doc, extra: str = "") -> tuple[str, str]:
    return d.id, fmt(d, extra)


def fmt(d: Doc, extra: str = "") -> str:
    owner = f" @{d.meta['owner']}" if d.meta.get("owner") else ""
    return f"  {d.id:<13} [{d.status}] {d.meta.get('title', '')}{owner}{('  — ' + extra) if extra else ''}"


def parse_kv(s: str):
    if "=" not in s:
        die(f"arguments should be key=value: {s}")
    k, v = s.split("=", 1)
    return k.strip(), parse_value(v)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]

# ---------------------------------------------------------------- next
LOOP_NAMES = {"ideation": "ideation loop", "production": "production loop", "playtest": "playtest loop"}
WHO_NAMES = {"human": "human", **LOOP_NAMES}


def thread_of(pl: Pipeline, d: Doc) -> "Doc | None":
    return next((pl.docs[x] for x in d.lst("from") if x.startswith("THREAD-") and x in pl.docs), None)


def tasks_of(pl: Pipeline, thread: Doc) -> list[Doc]:
    return [t for t in pl.downstream(thread.id) if t.kind == "task" and t.status != "cancelled"]


# ---------------------------------------------------------------- feedback (FB) and fixes
# FB destination: empty = waiting for human triage; "to-fix (who)" = triaged, waiting to be bundled by planning; "to-fix (who), TASK-x" / "TASK-x" = bundled into a task;
# "THREAD-x" = opened a new thread; "ignore: reason". A task's basis is a finalized thread, or an FB whose destination names it.
PENDING_FIX = "to-fix"


def fb_items(pl: Pipeline, b: Doc) -> list[dict]:
    return [it for e in pl.reg.entries_of(b.kind) if e.prefix == "FB" and e.routed
            for it in entry_items(b, e) if not it.get("loose")]


def route_ids(route: str, prefix: str = "TASK") -> list[str]:
    return [x for x in ID_LIKE_RE.findall(route or "") if x.startswith(prefix + "-")]


def task_fbs(pl: Pipeline, task: Doc) -> list[tuple[Doc, dict]]:
    """The FBs a task covers: those on the builds in its from whose destination names this task."""
    out = []
    for x in task.lst("from"):
        b = pl.docs.get(x)
        if b and b.kind == "build":
            out += [(b, it) for it in fb_items(pl, b) if task.id in route_ids(it["fields"]["route"])]
    return out


def pending_fixes(pl: Pipeline) -> list[tuple[Doc, dict]]:
    """FBs triaged as to-fix that are not yet bundled into a task."""
    return [(b, it) for b in pl.of("build") for it in fb_items(pl, b)
            if it["fields"]["route"].startswith(PENDING_FIX) and not route_ids(it["fields"]["route"])]


def untriaged_reports(pl: Pipeline) -> list[tuple[Doc, dict]]:
    """FBs not yet triaged (excluding builds in feedback: those go through the triage gate)."""
    return [(b, it) for b in pl.of("build") if b.status != "feedback"
            for it in fb_items(pl, b) if not it["fields"]["route"]]


def fb_line(b: Doc, it: dict) -> str:
    f = it["fields"]
    return f"  {b.id}#{f['id']:<6} [{f.get('severity', '')}] {f.get('text', '')[:60]}"


def fix_problems(pl: Pipeline, task: Doc) -> list[str]:
    fbs = task_fbs(pl, task)
    if not fbs:
        return []
    e = next((x for x in pl.reg.entries_of("task") if x.name == "fix"), None)
    done = {it["fields"].get("fb") for it in entry_items(task, e) if not it.get("loose")} if e else set()
    return [f"fix {b.id}#{it['fields']['id']} has no repro, root cause, or before/after evidence yet:"
            f"./loom add {task.id} fix fb={b.id}#{it['fields']['id']} repro=\"…\" cause=\"…\" before=\"…\" after=\"…\""
            for b, it in fbs if f"{b.id}#{it['fields']['id']}" not in done]


# ---------------------------------------------------------------- claim activity
def last_activity(pl: Pipeline, d: Doc) -> float:
    """When the claimant last left a trace (Unix seconds): the last write to this document in the ledger, the last commit on its branch,
    uncommitted changes in a worktree that has it checked out, taking the latest of the three. No separate heartbeat — these are traces naturally left by doing the work."""
    reg, ts = pl.reg, []
    if reg.ledger.enabled:
        out = git("log", "-1", "--format=%ct", "--", str(d.path), cwd=reg.ledger_root, check=False).stdout.strip()
        ts += [int(out)] if out else []
    else:
        ts.append(d.path.stat().st_mtime)
    branch = str(d.meta.get("branch") or "")
    if branch and is_git(reg.root):
        out = git("log", "-1", "--format=%ct", f"refs/heads/{branch}", "--", cwd=reg.root, check=False).stdout.strip()
        ts += [int(out)] if out else []
        wt = worktree_of(reg.root, branch)
        if wt:
            for line in git("status", "--porcelain", cwd=wt, check=False).stdout.splitlines():
                p = wt / line[3:].split(" -> ")[-1].strip('"')
                if p.exists():
                    ts.append(p.stat().st_mtime)
    return max(ts, default=0.0)


def worktree_of(root: Path, branch: str) -> Path | None:
    path = None
    for line in git("worktree", "list", "--porcelain", cwd=root, check=False).stdout.splitlines():
        if line.startswith("worktree "):
            path = Path(line[9:])
        elif line == f"branch refs/heads/{branch}":
            return path
    return None


def stale_after(reg: Registry) -> float:
    """How long a claim may go quiet before it's suspected interrupted (seconds); core config stale_after_hours, overridden by env var LOOM_STALE_AFTER_HOURS."""
    hours = os.environ.get("LOOM_STALE_AFTER_HOURS", "").strip() \
        or reg.module_config(reg.available["core"]).get("stale_after_hours", 2)
    return float(hours) * 3600


def idle_text(seconds: float) -> str:
    m = int(seconds // 60)
    return f"{m} min" if m < 120 else f"{m // 60} h"


def derived_next(pl: Pipeline, who: str) -> list[Todo]:
    """core's derivation rules (dependencies, upstream/downstream), active only when the corresponding kind exists."""
    K = pl.reg.kinds
    out: list[Todo] = []
    if who == "production" and {"thread", "task"} <= K.keys():
        threads = pl.of("thread", "production")
        out.append(Todo("Finalized, tasks not yet split → loom-planner", [row(t) for t in threads if not tasks_of(pl, t)], "planner"))
        fixes = pending_fixes(pl)
        out.append(Todo(f"{len(fixes)} to-fix items not bundled → loom-planner (bundle those from the same lane, with nearby code, doable in one session, into one task)",
                        [(b.id, fb_line(b, it)) for b, it in fixes], "planner"))
        now, limit = _time.time(), stale_after(pl.reg)
        doing = [(d, now - last_activity(pl, d)) for d in pl.of("task", "doing")]
        out.append(Todo("In progress", [row(d, f"activity {idle_text(i)} ago") for d, i in doing if i < limit]))
        out.append(Todo(f"Suspected interrupted (quiet for over {idle_text(limit)}) → hand to a new loom-implementer session to take over:"
                        "./loom start TASK-x --as <new-name> --worktree --takeover",
                        [row(d, f"quiet for {idle_text(i)}") for d, i in doing if i >= limit], "implementer", takeover=True))
        todo = pl.of("task", "todo")
        out.append(Todo("Claimable tasks → loom-implementer",
                        [row(d, d.meta.get("lane", "")) for d in todo if not pl.pending_deps(d)], "implementer"))
        out.append(Todo("Tasks waiting on dependencies", [row(d, "waiting on " + ", ".join(pl.pending_deps(d))) for d in todo if pl.pending_deps(d)]))
        out.append(Todo("All tasks done: the thread can be closed (./loom finish) → loom-integrator",
                        [row(t) for t in threads if (ts := tasks_of(pl, t)) and all(x.status == "done" for x in ts)],
                        "integrator"))
        if "build" in K:
            built = {x for b in pl.of("build") if b.status != "broken" for x in b.lst("from")}
            out.append(Todo("Thread closed, never in a build → loom-integrator",
                            [row(t) for t in pl.of("thread", "done") if t.id not in built], "integrator"))
    if who == "playtest" and "build" in K:
        out.append(Todo("Has playtest logs: summarize feedback → loom-playtest-analyst",
                        [row(b) for b in pl.of("build", "ready") if has_content(b.section("@sessions"))],
                        "playtest-analyst"))
    return out


def unstarted(reg: Registry) -> list[str]:
    """Where the project hasn't started yet: the vision has no one-liner, the tech stack has no runnable command."""
    def block(name: str, anchor: str) -> str:
        f = reg.root / "project" / name
        lines = f.read_text(encoding="utf-8").splitlines() if f.is_file() else []
        b = next((b for b in parse_blocks(lines) if b.anchor == anchor), None)
        return "\n".join(lines[b.start + 1:b.end]) if b else ""
    out = []
    if not has_content(block("vision.md", "pitch")):
        out.append("  what this game is hasn't been written down yet (project/vision.md)")
    cmds = [l for l in strip_comments(block("tech-stack.md", "commands")).splitlines()
            if l.strip() and not l.lstrip().startswith(("#", "```", "~~~"))]
    if not cmds:
        out.append("  the engine and platform aren't decided and there's no runnable command yet (project/tech-stack.md)")
    return out


def next_groups(reg: Registry, pl: Pipeline, who: str) -> list[Todo]:
    groups: list[Todo] = []
    if who == "human":
        groups.append(Todo("Getting off the ground: talk with the human per \"Getting off the ground\" in ./loom guide (/loom in Claude Code) — what game this is, what it should feel like, where it runs",
                           [("", l) for l in unstarted(reg)]))
        for g in reg.gates:
            groups.append(Todo(f"{g.get('name', g['id'])}: {g['question']}", [row(d) for d in pl.of(g["kind"], g["from"])], gate=g["id"]))
            groups.append(Todo(f"{g.get('name', g['id'])}: the basis changed after approval, waiting for you to approve again (an approval only holds for the version seen at the time)",
                               [row(d) for d in pl.of(g["kind"], *g.get("to", [])) if outdated(reg, d) is g], gate=g["id"]))
    for i in reg.inbox:
        if i["who"] == who and i["kind"] in reg.kinds:
            extra = i.get("show", "")
            groups.append(Todo(i["title"], [row(d, str(d.meta.get(extra, "")) if extra else "")
                                            for d in pl.of(i["kind"], *i.get("statuses", []))], i.get("role", "")))
    groups += derived_next(pl, who)
    if who == "human" and "build" in reg.kinds:
        groups.append(Todo("Problem reports awaiting your triage (found by Agents): decide each as to-fix / new thread / ignore",
                           [(b.id, fb_line(b, it)) for b, it in untriaged_reports(pl)]))
    if who == "human":
        qs = [(d.id, f"  {d.id:<13} {q}") for d in pl.docs.values()
              if d.status not in reg.kinds[d.kind]["terminal"] for q in d.open_questions()]
        groups.append(Todo("Open questions", qs))
    else:                                    # deliverables with expired approvals and those derived from them don't move forward until a human approves again
        stop = held(pl)
        for g in groups:
            g.items = [it for it in g.items if it[0] not in stop]
    return [g for g in groups if g.items]
