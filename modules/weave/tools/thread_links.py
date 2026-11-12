"""Relations between deliverables in core's practice: which thread a task belongs to, where a piece of feedback (FB) went, which task is fixing which FB.

This practice's hooks and commands, and modules depending on it, all take it from here (`from modules.weave.tools.thread_links import thread_of`).

FB destination: empty = waiting for human triage; "to-fix (who)" = triaged, waiting to be bundled by planning; "to-fix (who), TASK-x" / "TASK-x" = bundled into a task;
"THREAD-x" = opened a new thread; "ignore: reason". A task's basis is a finalized thread, or an FB whose destination names it.
"""
import loom

PENDING_FIX = "to-fix"
DECLINED = "ignore"


def thread_of(pl, d):
    return next((pl.docs[x] for x in d.lst("from") if x.startswith("THREAD-") and x in pl.docs), None)


def tasks_of(pl, thread):
    return [t for t in pl.downstream(thread.id) if t.kind == "task" and t.status != "cancelled"]


def fb_items(pl, b):
    return [it for e in pl.reg.entries_of(b.kind) if e.prefix == "FB" and e.routed
            for it in loom.entry_items(b, e) if not it.get("loose")]


def route_ids(route, prefix="TASK"):
    return [x for x in loom.ID_LIKE_RE.findall(route or "") if x.startswith(prefix + "-")]


def task_fbs(pl, task):
    """The FBs a task covers: those on the builds in its from whose destination names this task."""
    out = []
    for x in task.lst("from"):
        b = pl.docs.get(x)
        if b and b.kind == "build":
            out += [(b, it) for it in fb_items(pl, b) if task.id in route_ids(it["fields"]["route"])]
    return out


def pending_fixes(pl):
    """FBs triaged as to-fix that are not yet bundled into a task."""
    return [(b, it) for b in pl.of("build") for it in fb_items(pl, b)
            if it["fields"]["route"].startswith(PENDING_FIX) and not route_ids(it["fields"]["route"])]


def untriaged_reports(pl):
    """FBs not yet triaged (excluding builds in feedback: those go through the triage gate)."""
    return [(b, it) for b in pl.of("build") if b.status != "feedback"
            for it in fb_items(pl, b) if not it["fields"]["route"]]


def fb_line(b, it):
    f = it["fields"]
    return f"  {b.id}#{f['id']:<6} [{f.get('severity', '')}] {f.get('text', '')[:60]}"


def fix_problems(pl, task):
    """Before a fix task goes to review: every FB it covers needs a repro, a root cause, and before/after evidence."""
    fbs = task_fbs(pl, task)
    if not fbs:
        return []
    e = next((x for x in pl.reg.entries_of("task") if x.name == "fix"), None)
    done = {it["fields"].get("fb") for it in loom.entry_items(task, e) if not it.get("loose")} if e else set()
    return [f"fix {b.id}#{it['fields']['id']} has no repro, root cause, or before/after evidence yet:"
            f"./loom add {task.id} fix fb={b.id}#{it['fields']['id']} repro=\"…\" cause=\"…\" before=\"…\" after=\"…\""
            for b, it in fbs if f"{b.id}#{it['fields']['id']}" not in done]
