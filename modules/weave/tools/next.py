"""core's next hook: computed to-dos (the ones declarative [[inbox]] can't express: dependencies, upstream/downstream, claim activity, feedback destinations).

Outputs a JSON array, each item {"who", "title", "items": [[ID, one line for humans], …], "role", "takeover"}.
"""
import json
import time

import loom
from modules.weave.tools.thread_links import fb_line, pending_fixes, tasks_of, untriaged_reports


def unstarted(reg):
    """Where the project hasn't started yet: the vision has no one-liner, the tech stack has no runnable command."""
    def block(name, anchor):
        f = reg.root / "project" / name
        lines = f.read_text(encoding="utf-8").splitlines() if f.is_file() else []
        b = next((b for b in loom.parse_blocks(lines) if b.anchor == anchor), None)
        return "\n".join(lines[b.start + 1:b.end]) if b else ""
    out = []
    if not loom.has_content(block("vision.md", "pitch")):
        out.append("  what this game is hasn't been written down yet (project/vision.md)")
    cmds = [l for l in loom.strip_comments(block("tech-stack.md", "commands")).splitlines()
            if l.strip() and not l.lstrip().startswith(("#", "```", "~~~"))]
    if not cmds:
        out.append("  the engine and platform aren't decided and there's no runnable command yet (project/tech-stack.md)")
    return out


def main():
    reg = loom.project()
    pl = loom.Pipeline(reg)
    row, out = loom.row, []

    def group(who, title, items, role="", takeover=False):
        if items:
            out.append({"who": who, "title": title, "items": items, "role": role, "takeover": takeover})

    group("human", "Getting off the ground: talk with the human per \"Getting off the ground\" in ./loom guide (/loom in Claude Code) — what game this is, what it should feel like, where it runs",
          [("", l) for l in unstarted(reg)])
    group("human", "Problem reports awaiting your triage (found by Agents): decide each as to-fix / new thread / ignore",
          [(b.id, fb_line(b, it)) for b, it in untriaged_reports(pl)])

    threads = pl.of("thread", "production")
    group("production", "Finalized, tasks not yet split → loom-planner", [row(t) for t in threads if not tasks_of(pl, t)], "planner")
    fixes = pending_fixes(pl)
    group("production", f"{len(fixes)} to-fix items not bundled → loom-planner (bundle those from the same lane, with nearby code, doable in one session, into one task)",
          [(b.id, fb_line(b, it)) for b, it in fixes], "planner")
    now, limit = time.time(), loom.stale_after(reg)
    doing = [(d, now - loom.last_activity(pl, d)) for d in pl.of("task", "doing")]
    group("production", "In progress", [row(d, f"activity {loom.idle_text(i)} ago") for d, i in doing if i < limit])
    group("production", f"Suspected interrupted (quiet for over {loom.idle_text(limit)}) → hand to a new loom-implementer session to take over:"
          "./loom start TASK-x --as <new-name> --worktree --takeover",
          [row(d, f"quiet for {loom.idle_text(i)}") for d, i in doing if i >= limit], "implementer", takeover=True)
    todo = pl.of("task", "todo")
    group("production", "Claimable tasks → loom-implementer",
          [row(d, d.meta.get("lane", "")) for d in todo if not pl.pending_deps(d)], "implementer")
    group("production", "Tasks waiting on dependencies", [row(d, "waiting on " + ", ".join(pl.pending_deps(d))) for d in todo if pl.pending_deps(d)])
    group("production", "All tasks done: the thread can be closed (./loom finish) → loom-integrator",
          [row(t) for t in threads if (ts := tasks_of(pl, t)) and all(x.status == "done" for x in ts)], "integrator")
    built = {x for b in pl.of("build") if b.status != "broken" for x in b.lst("from")}
    group("production", "Thread closed, never in a build → loom-integrator",
          [row(t) for t in pl.of("thread", "done") if t.id not in built], "integrator")

    group("playtest", "Has playtest logs: summarize feedback → loom-playtest-analyst",
          [row(b) for b in pl.of("build", "ready") if loom.has_content(b.section("@sessions"))], "playtest-analyst")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
