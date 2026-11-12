"""core's context hook: what someone taking over a deliverable needs to see besides the deliverable itself.

Tasks: the spec slice of its thread, the acceptance criteria it covers, the open questions it's waiting on, the feedback it was derived from.
thread / build: the fixes attached to it (computed, not written).
"""
import os
import re
import subprocess

import loom
from modules.weave.tools.thread_links import task_fbs, tasks_of, thread_of

# Implementing a task only needs these blocks of its thread's spec; the rest (prototype, tuning log, records) stays in the thread; use ./loom show THREAD-x#spec when needed
TASK_SPEC_SLICE = ("spec.goal", "spec.params", "spec.constraints", "spec.carryover")


def task_context(reg, pl, task):
    out = []
    th = thread_of(pl, task)
    if th:
        out.append(f"# Spec slice of its thread {th.id} (full spec: ./loom show {th.id}#spec)\n")
        covers = task.lst("covers")
        acs = {it["fields"]["id"]: it["line"].strip()
               for e in reg.entries_of("thread") if e.anchor == "spec.ac" for it in loom.entry_items(th, e)
               if it["fields"].get("id")}
        out.append("## Acceptance criteria this task covers")
        out += [acs.get(x, f"- {x}: ({th.id} doesn't have this one)") for x in covers] or ["(covers is empty)"]
        out.append("")
        for anchor in TASK_SPEC_SLICE:
            b = th.block(anchor)
            if b and loom.has_content(th.section("@" + anchor)):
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
                for it in loom.entry_items(src, e) if task.id in it["line"]]
        if rows:
            out += [f"# Entries of {src.id} this task was derived from", *rows, ""]
    return "\n".join(out)


def is_ancestor(root, a, b):
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root, capture_output=True).returncode == 0


def build_fixes(reg, pl, b):
    """Fixes included in this release: fix tasks in this build's commits but not in the previous build's; without git, look at the build's from."""
    fix_tasks = [t for t in pl.of("task", "done") if task_fbs(pl, t)]
    commit = str(b.meta.get("commit") or "")
    if not (commit and loom.is_git(reg.root) and loom.git("cat-file", "-e", commit, cwd=reg.root, check=False).returncode == 0):
        return [t for t in fix_tasks if t.id in b.lst("from")]
    prev = [x for x in pl.of("build") if x.id < b.id and x.meta.get("commit")]
    prev_commit = str(max(prev, key=lambda x: x.id).meta["commit"]) if prev else ""
    out = []
    for t in fix_tasks:
        m = re.search(r"@(\w+)$", str(t.meta.get("merged") or ""))
        if m and is_ancestor(reg.root, m.group(1), commit) and not (prev_commit and is_ancestor(reg.root, m.group(1), prev_commit)):
            out.append(t)
    return out


def fix_row(pl, t):
    refs = ", ".join(f"{b.id}#{it['fields']['id']}" for b, it in task_fbs(pl, t))
    return f"  {t.id:<11} [{t.status}] {t.meta.get('title', '')} — {refs}"


def fixes_view(reg, pl, d):
    if d.kind == "thread":
        rows = [fix_row(pl, t) for t in tasks_of(pl, d) if task_fbs(pl, t)]
        return "# Fixes (tasks from feedback, attached to this thread)\n" + "\n".join(rows) if rows else ""
    if d.kind == "build":
        rows = [fix_row(pl, t) for t in build_fixes(reg, pl, d)]
        return "# Fixes included in this release\n" + "\n".join(rows) if rows else ""
    return ""


if __name__ == "__main__":
    reg = loom.project()
    pl = loom.Pipeline(reg)
    d = pl.get(os.environ["LOOM_ID"])
    text = task_context(reg, pl, d) if d.kind == "task" else fixes_view(reg, pl, d)
    if text:
        print(text)
