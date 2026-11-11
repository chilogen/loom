"""Deliverable commands: new / show / set / add / resolve / claim / board."""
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
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    sys.exit("Loom needs Python 3.11+ (it uses the standard library's tomllib)")

from .base import *  # noqa: F401,F403
from .document import *  # noqa: F401,F403
from .entries import *  # noqa: F401,F403
from .registry import *  # noqa: F401,F403
from .pipeline import *  # noqa: F401,F403
from .assembly import *  # noqa: F401,F403


# ====================================================================== deliverable commands
def cmd_new(reg: Registry, a):
    reg.ledger.write(lambda: _new(reg, a), f"new {a.kind} {a.title}")


def _new(reg: Registry, a, triaged_by: str = "", quiet_hooks=False):
    pl = Pipeline(reg)
    if a.kind not in reg.kinds:
        die(f"unknown kind {a.kind!r}; available: {' '.join(reg.kinds)}")
    k = reg.kinds[a.kind]
    id_ = pl.next_id(a.kind)
    slug = a.slug if a.slug is not None else slugify(a.title)
    stem = f"{id_}-{slug}" if slug else id_
    froms, routes = [], []            # --from BUILD-0003#FB-2: the source is BUILD-0003, and the new ID is written back into FB-2's "→ destination"
    for f in a.from_ or []:
        doc_id, _, entry_id = f.partition("#")
        if doc_id not in pl.docs:
            die(f"--from {doc_id} doesn't exist")
        if entry_id:
            routes.append((doc_id, entry_id))
        if doc_id not in froms:
            froms.append(doc_id)
    gate_by = triaged_by or os.environ.get("LOOM_GATE_BY", "").strip()
    triage_now = set()                # FBs not yet triaged: this is the human's triage, and the destination records who
    for doc_id, entry_id in routes:   # first make sure the entries exist and can be derived from, then create
        src = pl.docs[doc_id]
        it = next((it for e in reg.entries_of(src.kind) for it in entry_items(src, e)
                   if it["fields"].get("id") == entry_id and not it.get("loose")), None)
        if it is None:
            die(f"{doc_id} has no well-formed {entry_id}")
        route = it["fields"].get("route", "")
        if src.kind == "build" and entry_id.startswith("FB-"):
            if route.startswith("ignore"):
                die(f"{doc_id}#{entry_id} was triaged as ignore: {route}")
            if not route and not gate_by:
                die(f"{doc_id}#{entry_id} isn't triaged yet. Where feedback goes is a human's judgment: if the human decided in this conversation, "
                    f"then LOOM_GATE_BY=<human> ./loom new …; if it isn't decided, stop and ask a human (./loom next human lists what awaits triage)")
            if not route:
                triage_now.add((doc_id, entry_id))
    if a.kind == "task" and not any(f.startswith("THREAD-") for f in froms) \
            and not any(d.startswith("BUILD-") for d, _ in routes):
        die("a task needs a basis: a finalized thread (--from THREAD-x), or triaged feedback (--from BUILD-x#FB-n)."
            "Change requests that don't come from the spec are recorded as feedback first: ./loom report \"<symptom>\"")
    code = ""
    if k.get("code_dir"):
        code_dir = reg.root / k["code_dir"] / stem
        code = pl.rel(code_dir) + "/"
    text = reg.template(a.kind).read_text(encoding="utf-8")
    subst = {"id": id_, "title": a.title, "date": today(), "from": format_value(froms), "code": code,
             "version": loom_version()}
    for key, val in subst.items():
        text = text.replace("{{" + key + "}}", val)
    text = re.sub(r"\{\{from\.(\w+)\}\}\n?", lambda m: collect_from(reg, pl, froms, m.group(1)), text)
    out = pl.root / k["dir"] / f"{stem}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    if code:
        code_dir.mkdir(parents=True, exist_ok=True)
        if k.get("code_template"):
            t = (k["module"].dir / k["code_template"]).read_text(encoding="utf-8")
            (code_dir / "README.md").write_text(t.replace("{{id}}", id_).replace("{{title}}", a.title), encoding="utf-8")
    print(f"{id_}  {pl.rel(out)}")
    if code:
        print(f"code  {code}")
    doc = load_doc(out, a.kind)
    pl.docs[id_] = doc
    for doc_id, entry_id in routes:
        src = pl.docs[doc_id]
        val = f"{id_} (triaged by {gate_by})" if (doc_id, entry_id) in triage_now else id_
        line = entry_resolve(src, entry_id, val, reg, append_ids=True)
        save_doc(src, {"updated": today()})
        print(f"  ↳ {doc_id}#{entry_id}: {line}")
    reg.run_hooks(f"{a.kind}:{doc.status}", doc, quiet=quiet_hooks)
    if a.set:
        pl.transition(doc, dict(parse_kv(x) for x in a.set))
    return doc


def collect_from(reg: Registry, pl: "Pipeline", froms: list[str], what: str) -> str:
    """Template placeholders {{from.list}}: list of sources (a thread with its tasks); {{from.<entry-name>}}: this kind of entry gathered from every source."""
    out = []
    for f in froms:
        d = pl.docs[f]
        if what == "list":
            tasks = [t.id for t in tasks_of(pl, d)] if d.kind == "thread" else []
            out.append(f"- {d.id} {d.meta.get('title', '')}" + (f" ({', '.join(tasks)})" if tasks else ""))
        elif any(e.name == what for e in reg.entries_of(d.kind)):
            e = reg.entry(d.kind, what)
            out += [f"- {d.id} " + re.sub(r"^-\s*(\[[ xX]\]\s*)?", "", it["line"])
                    for it in entry_items(d, e) if not it.get("loose")]
    return "".join(l + "\n" for l in out)


def cmd_show(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    doc_id, _, part = a.id.partition("#")
    d = pl.get(doc_id)
    if part:
        print(show_part(reg, d, part))
        return
    print(f"# {pl.rel(d.path)}\n")
    print(d.path.read_text(encoding="utf-8"))
    if d.kind == "task" and (ctx := task_context(reg, pl, d)):
        print(ctx)
    print("# Chains")
    for key in ("from", "depends_on", "resolved_by"):
        for u in d.lst(key):
            ud = pl.docs.get(u)
            print(f"  ↑ {key:<11} {u} [{ud.status if ud else 'missing'}] {ud.meta.get('title', '') if ud else ''}")
    for dd in pl.downstream(d.id):
        print(f"  ↓ {dd.kind:<11} {dd.id} [{dd.status}] {dd.meta.get('title', '')}")
    from .fixes import fixes_view
    if fixes := fixes_view(reg, pl, d):
        print(fixes)


def show_part(reg: Registry, d: Doc, part: str) -> str:
    """ID#anchor → that block (with sub-blocks); ID#entry-id → that line."""
    lines = d.lines
    if b := d.block(part.lstrip("@")):
        return "\n".join(lines[b.start:b.end]).rstrip() + "\n"
    for e in reg.entries_of(d.kind):
        for it in entry_items(d, e):
            if it["fields"].get("id") == part:
                return it["line"].strip()
    anchors = " ".join(f"#{b.anchor}" for b in d.blocks() if b.anchor and b.level == 2)
    die(f"{d.id} has no #{part}. Available sections: {anchors}; or an entry ID, e.g. #AC-1, #Q-2")


# Implementing a task only needs these blocks of its thread's spec; the rest (prototype, tuning log, records) stays in the thread; use ./loom show THREAD-x#spec when needed
TASK_SPEC_SLICE = ("spec.goal", "spec.params", "spec.constraints", "spec.carryover")


def task_context(reg: Registry, pl: Pipeline, task: Doc) -> str:
    """Inline the upstream content a task needs: the original text of covered ACs, spec slices, this task's open questions, the feedback it was derived from."""
    out = []
    th = thread_of(pl, task)
    if th:
        out.append(f"# Spec slice of its thread {th.id} (full spec: ./loom show {th.id}#spec)\n")
        covers = task.lst("covers")
        acs = {it["fields"]["id"]: it["line"].strip()
               for e in reg.entries_of("thread") if e.anchor == "spec.ac" for it in entry_items(th, e)
               if it["fields"].get("id")}
        out.append("## Acceptance criteria this task covers")
        out += [acs.get(x, f"- {x}: ({th.id} doesn't have this one)") for x in covers] or ["(covers is empty)"]
        out.append("")
        for anchor in TASK_SPEC_SLICE:
            b = th.block(anchor)
            if b and has_content(th.section("@" + anchor)):
                out.append("\n".join(th.lines[b.start:b.end]).rstrip())
                out.append("")
        qs = [q for q in th.open_questions() if task.id in q]
        if qs:
            out += ["## Open questions this task is waiting on", *qs, ""]
    for x in task.lst("from"):
        src = pl.docs.get(x)
        if not src or src.kind == "thread":
            continue
        rows = [it["line"].strip() for e in reg.entries_of(src.kind) if e.routed
                for it in entry_items(src, e) if task.id in it["line"]]
        if rows:
            out += [f"# Entries of {src.id} this task was derived from", *rows, ""]
    return "\n".join(out)


# ---------------------------------------------------------------- snag → upstream
GITHUB_RE = re.compile(r"^(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?$")


def upstream_github(reg: Registry) -> str:
    """owner/name of the GitHub repository upstream Loom lives in; when upstream is a local path, look at its origin. Returns an empty string if not found."""
    src = str(reg.config.get("upstream", {}).get("source", "")).strip()
    local = reg.root / Path(src).expanduser() if src else None      # with an absolute path, the / operator takes the right side
    if local and not GITHUB_RE.match(src) and local.is_dir():
        src = git("remote", "get-url", "origin", cwd=local, check=False).stdout.strip()
    m = GITHUB_RE.match(src)
    return m.group(1) if m else ""


def snag_handoff(reg: Registry, d: Doc) -> str:
    body = re.sub(r"^# .*\n", "", strip_comments(d.body), count=1).strip()
    body = re.sub(r"[ \t]+$", "", body, flags=re.M)
    return (f"> Loom snag {d.id}: a place where an Agent in project `{reg.root.name}` couldn't proceed with only `./loom` and its hints, and needed to read `.loom/`."
            f"Loom version at the time {d.meta.get('loom_version') or '?'}, reported by {d.meta.get('reported_by') or '?'}.\n"
            f"> Reading this alone should be enough to act; once fixed, write {d.id} in the commit message and prove it per the \"Acceptance\" section.\n\n{body}\n")


def cmd_snag(reg: Registry, a):
    reg.ledger.refresh()
    pl = Pipeline(reg)
    d = pl.get(a.id)
    if d.kind != "snag":
        die(f"{d.id} isn't a snag (SNAG-)")
    if d.status != "open":
        die(f"{d.id} is {d.status}; only open snags can be handed over")
    if problems := [p for p in pl.entry_problems(d, "sent") if "sent_to" not in p]:
        die(f"{d.id} can't be handed upstream yet:\n" + "\n".join("  - " + p for p in problems))
    repo = upstream_github(reg)
    if not repo:
        die("can't find upstream Loom's GitHub repository ([upstream] source in loom.toml is empty, isn't a GitHub URL, or the local path has no GitHub origin)."
            f"\nhand the content of ./loom show {d.id} to the upstream maintainers, then ./loom set {d.id} status=sent sent_to=<where it went>")
    if not shutil.which("gh"):
        die("needs the GitHub CLI (gh), logged in with gh auth login")
    # External side effects stay outside the ledger transaction: a rejected ledger push replays the transaction, and the issue must not be opened twice
    r = subprocess.run(["gh", "issue", "create", "-R", repo, "--title", f"[{d.id}] {d.meta.get('title', '')}",
                        "--body-file", "-"], input=snag_handoff(reg, d), capture_output=True, text=True)
    if r.returncode:
        die(f"gh issue create failed:\n{(r.stderr or r.stdout).strip()}")
    url = r.stdout.strip().splitlines()[-1]
    def mark_sent():
        p2 = Pipeline(reg)
        p2.transition(p2.get(d.id), {"status": "sent", "sent_to": url})
    reg.ledger.write(mark_sent, f"{d.id} handed upstream {url}")
    print(f"{d.id} → {url}")


def cmd_set(reg: Registry, a):
    proxy = os.environ.get("LOOM_GATE_BY", "").strip()
    reg.ledger.write(lambda: _set(reg, a), f"{a.id} " + " ".join(a.pairs) + (f" (on behalf of {proxy})" if proxy else ""))


def _set(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    updates = dict(parse_kv(x) for x in a.pairs)
    pl.transition(d, updates)
    print(f"{d.id} " + " ".join(f"{k}={format_value(v)}" for k, v in updates.items()))


def cmd_add(reg: Registry, a):
    if not a.entry:
        reg.ledger.refresh()
        d = Pipeline(reg).get(a.id)
        for e in reg.entries_of(d.kind):
            print(f"  {e.name:<10} {e.label or '':<8} @{e.anchor:<16} {e.line}")
        return
    reg.ledger.write(lambda: _add(reg, a), f"{a.id} add {a.entry}")


def _add(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    e = reg.entry(d.kind, a.entry)
    vals = dict(parse_kv(x) for x in a.pairs)
    if "by" in [f for f, _ in e.fields()] and not vals.get("by") and os.environ.get("LOOM_AGENT", "").strip():
        vals["by"] = os.environ["LOOM_AGENT"].strip()      # with an order taken (LOOM_ORDER), this is the order's role
    blocked = pl.get(vals["from"]) if e.blocks and vals.get("from") else None
    if blocked and blocked.kind != "task":
        die(f"from={blocked.id}: only tasks get blocked by entries")
    ref, line = entry_add(d, e, vals)
    save_doc(d, {"updated": today()})
    print(f"{d.id}#{ref}  {line}" if e.prefix else f"{d.id} @{e.anchor}  {line}")
    if blocked and blocked.status not in reg.kinds["task"]["terminal"]:
        pl.transition(blocked, {"status": "blocked", "blocked_reason": f"waiting on {d.id}#{ref} {vals.get('title', '')}".rstrip()})
        print(f"  ↳ {blocked.id} → blocked")


def unblock_after(reg: Registry, pl: "Pipeline", d: Doc, entry_id: str):
    """When the resolved entry is a task's last blocker, restore the task to todo."""
    for e in reg.entries_of(d.kind):
        if not e.blocks:
            continue
        items = [it for it in entry_items(d, e) if not it.get("loose")]
        hit = next((it for it in items if it["fields"].get("id") == entry_id), None)
        task_id = hit["fields"].get("from") if hit else ""
        if not task_id or task_id not in pl.docs or pl.docs[task_id].status != "blocked":
            continue
        if any(it["fields"].get("from") == task_id and not it["fields"].get("done") for it in items):
            continue
        pl.transition(pl.docs[task_id], {"status": "todo", "blocked_reason": ""})
        print(f"  ↳ {task_id} → todo (the questions blocking it are all resolved)")


def cmd_resolve(reg: Registry, a):
    reg.ledger.write(lambda: _resolve(reg, a), f"resolve {a.ref}")


def _resolve(reg: Registry, a):
    doc_id, _, entry_id = a.ref.partition("#")
    if not entry_id:
        die("write it as <ID>#<entry>, e.g. BUILD-0003#FB-2, THREAD-0001#Q-1")
    pl = Pipeline(reg)
    d = pl.get(doc_id)
    route = a.route or ""
    if d.kind == "build" and entry_id.startswith("FB-"):
        by = os.environ.get("LOOM_GATE_BY", "").strip()
        if not by:
            die(f"where feedback goes (to-fix / new thread / ignore) is a human's triage: if the human decided in this conversation, "
                f"then LOOM_GATE_BY=<human> ./loom resolve {a.ref} \"{route or 'to-fix'}\"; if it isn't decided, stop and ask a human")
        if route and by not in route:
            route = f"{route} ({by})"
    line = entry_resolve(d, entry_id, route, reg)
    save_doc(d, {"updated": today()})
    print(f"{doc_id}#{entry_id}  {line}")
    unblock_after(reg, pl, d, entry_id)

def cmd_claim(reg: Registry, a):
    reg.ledger.write(lambda: _claim(reg, a), f"{a.id} claim by {a.as_}")


def _claim(reg: Registry, a):
    pl = Pipeline(reg)
    d = pl.get(a.id)
    if not reg.kinds[d.kind].get("claimable"):
        die(f"kind {d.kind} can't be claimed")
    from .orders import order_of_token, order_file, read_order, active
    token = os.environ.get("LOOM_ORDER", "").strip()
    held = order_of_token(reg, token)
    if held.get("id") == d.id:                    # holding this task's order: the claim already happened when the order was taken, and the identity is the order's role
        a.as_ = held["as"]
    owner = d.meta.get("owner") or ""
    theirs = read_order(reg, d.id, owner) if owner else {}
    # The claimant is whoever took the order: a session not holding that order counts as someone else even under the same name (checked when the order was taken, not again)
    ordered = active(theirs) and theirs.get("token") != token and not getattr(a, "by_order", False)
    took = ""
    if d.status == "doing" and owner and (owner != a.as_ or ordered) and not a.force:
        idle, limit = time.time() - last_activity(pl, d), stale_after(reg)
        if not a.takeover:
            die(f"{d.id} is already claimed by {owner} (activity {idle_text(idle)} ago)")
        if idle < limit:
            die(f"{d.id}'s claimant {owner} had activity {idle_text(idle)} ago, less than {idle_text(limit)}; can't take over")
        took = f"took over from {owner} (quiet for {idle_text(idle)})"
        if ordered:                               # the claim was taken over, so the predecessor's order is void: the old token can no longer post
            order_file(reg, d.id, owner).unlink()
    if d.status not in ("todo", "doing") and not a.force:
        die(f"{d.id} has status {d.status}; it can't be claimed")
    pending = pl.pending_deps(d)
    if pending and not a.force:
        die(f"{d.id}: dependencies unfinished: {', '.join(pending)}")
    pl.transition(d, {"status": "doing", "owner": a.as_})
    if took:
        entry_add(d, reg.entry("task", "progress"), {"by": a.as_, "text": took})
        save_doc(d, {"updated": today()})
    print(f"{d.id} claimed by {a.as_}" + (f": {took}" if took else ""))

def cmd_board(reg: Registry, a):
    if a.write:
        return reg.ledger.write(lambda: _board(reg, a), "board")
    reg.ledger.refresh()
    _board(reg, a)


def _board(reg: Registry, a):
    pl = Pipeline(reg)
    out = [f"# Board\n\n> {GENERATED_HEADER} (loom board --write, {today()})\n"]
    for kind, k in reg.kinds.items():
        docs = pl.of(kind)
        if not docs:
            continue
        summary = " · ".join(f"{s} {n}" for s in k["statuses"] if (n := sum(d.status == s for d in docs)))
        out.append(f"## {k['prefix']} ({k['loop']})  {summary}\n")
        active = [d for d in docs if d.status not in k["terminal"]]
        if active:
            out.append("| ID | Status | Title | Owner |\n|---|---|---|---|")
            out += [f"| {d.id} | {d.status} | {d.meta.get('title', '')} | {d.meta.get('owner', '')} |" for d in active]
            out.append("")
    text = "\n".join(out)
    if a.write:
        p = pl.root / ("README.md" if reg.ledger.enabled else "pipeline/BOARD.md")  # on GitHub the ledger branch's home page is the board
        p.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {pl.rel(p)}")
    else:
        print(text)
