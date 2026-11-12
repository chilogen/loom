# AGENTS.md

This is the **Loom framework repository**, not a game project: the engine `loom.py` `loomkit/`, the skeleton `core/`, modules `modules/`.

- **Taking work means reading one ticket.** To implement a scenario in `scenarios/todo/`, read the design sections its header points to, and nothing else first. When `scenarios/todo/` is empty, pick the first one in `requirements/` (file names start with the human-set priority; `1-high-` goes first), and to start, `git mv` it into this piece of work's session (that is the claim); if it has no scenarios yet, first write the design or scenarios for a human to approve. Fixing a small problem doesn't need a scenario.
- **No need to memorize rules.** jitr puts each rule in front of you the moment you hit a boundary; do as it says.
- **One thing, one session.** Until committed, it's all the same thing; if you find what's at hand is no longer the same thing: if the change is only a few lines, ask the human whether to fold it into this one, and fold it if they agree; otherwise open another worktree and start another.
- **Accept against the scenarios.** It's done only when `scenarios/run` passes in full. Scenarios are acceptance criteria approved by humans; when they fail, change the code, not the scenarios.

`README.md` is an introduction for humans; no need to read it before starting.
