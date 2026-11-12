"""Conditions that core's practice needs to compute (the ones declarations can't express), hooked on three moments:

  enter   a deliverable is about to enter a status (<kind>:<status> hook): evidence for fix tasks, a destination for every FB before a build is triaged
  new     a deliverable is about to be created (new:<kind> hook): task basis; ignored feedback can't be derived from
  check   ./loom check: acceptance criteria coverage, tasks of closed threads, task basis, whether the thread is finalized

When not met, print the reason and exit non-zero; lines starting with `WARN ` are warnings.
"""
import os
import re
import sys

import loom
from modules.weave.tools.thread_links import DECLINED, fb_items, fix_problems, task_fbs, tasks_of, thread_of


def enter(pl):
    d = pl.get(os.environ["LOOM_ID"])
    status = os.environ["LOOM_POINT"].split(":", 1)[1]
    if d.kind == "task":
        return fix_problems(pl, d)
    if d.kind == "build" and status == "triaged":
        return [f"this FB has no destination yet (./loom resolve {d.id}#FB-n \"<destination>\", or end the line with → TASK-… / → THREAD-… / → ignore: reason): {l.strip()[:40]}"
                for l in loom.strip_comments(d.section("@feedback")).splitlines()
                if re.match(r"^\s*-\s*FB-\d+", l) and "→" not in l]
    return []


def new(pl):
    kind = os.environ["LOOM_POINT"].split(":", 1)[1]
    froms = os.environ.get("LOOM_FROM", "").split()
    out = []
    for f in froms:
        doc_id, _, entry_id = f.partition("#")
        b = pl.docs.get(doc_id)
        if b and b.kind == "build" and entry_id.startswith("FB-"):
            route = next((it["fields"]["route"] for it in fb_items(pl, b) if it["fields"].get("id") == entry_id), "")
            if route.startswith(DECLINED):
                out.append(f"{doc_id}#{entry_id} was triaged as ignore: {route}")
    if kind == "task" and not any(f.startswith("THREAD-") for f in froms) \
            and not any(f.startswith("BUILD-") and "#" in f for f in froms):
        out.append("a task needs a basis: a finalized thread (--from THREAD-x), or triaged feedback (--from BUILD-x#FB-n)."
                   "Change requests that don't come from the spec are recorded as feedback first: ./loom report \"<symptom>\"")
    return out


def check(pl):
    out = []
    for d in pl.docs.values():
        where = pl.rel(d.path)
        E = lambda m: out.append(f"{where}: {m}")              # noqa: E731
        W = lambda m: out.append(f"WARN {where}: {m}")         # noqa: E731
        if d.kind == "thread" and d.status in ("production", "done"):
            acs = sorted(set(re.findall(r"\bAC-\d+\b", loom.strip_comments(d.section("@spec.ac")))), key=lambda x: int(x[3:]))
            if not acs:
                W("the spec has no numbered acceptance criteria (AC-n)")
            covered = {c for t in tasks_of(pl, d) for c in t.lst("covers")}
            if tasks_of(pl, d) and (missing := [x for x in acs if x not in covered]):
                W(f"acceptance criteria not covered by any task: {', '.join(missing)}")
            if d.status == "done" and (undone := [t.id for t in tasks_of(pl, d)
                                                   if t.status != "done" and thread_of(pl, t) is d
                                                   and not any(x.startswith("BUILD-") for x in t.lst("from"))]):
                E(f"thread closed but still has unfinished tasks: {', '.join(undone)}")
        if d.kind == "task":
            if not thread_of(pl, d) and not task_fbs(pl, d) and d.status != "cancelled":
                E("task has no basis: from needs a finalized thread (THREAD-), or triaged feedback (--from BUILD-x#FB-n; report problems with ./loom report first)")
            th = thread_of(pl, d)
            if th and d.status in ("doing", "review", "done") and th.status in ("sketch", "prototype", "review"):
                E(f"its {th.id} isn't finalized yet ({th.status}); can't start")
            if d.status in ("review", "done"):
                for msg in fix_problems(pl, d):
                    E(f"status {d.status}: {msg}")
    return out


if __name__ == "__main__":
    problems = {"enter": enter, "new": new, "check": check}[sys.argv[1]](loom.Pipeline(loom.project()))
    print("\n".join(problems))
    sys.exit(1 if any(not p.startswith("WARN ") for p in problems) else 0)
