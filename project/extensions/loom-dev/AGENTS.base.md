# AGENTS.md

This is the **Loom framework repository**, and it's a Loom project itself. The engine `loom.py` `loomkit/`, `core/` and `modules/` at the repository root are this project's product; `./loom` runs the engine version locked in `loom.lock`, regardless of the source being edited in the workspace.

- **To take work, ask `./loom next`.** One thing is one requirement (`REQ-`): `./loom order <ID> --as developer` takes it (that is the claim) and names the `workspace` prepared for it — continue there; it contains the design sections it points to, and nothing else needs reading first. A small problem is a defect (`FIX-`), which lands the same way; main changes only by landing.
- **Judgment belongs to humans.** The design needs human confirmation and the scenarios human approval before building can start; which goes first is also decided by humans. No design or scenarios yet: write them into that section of the requirement and stop to show a human.
- **No need to memorize rules.** jitr puts each rule in front of you the moment you hit a boundary; do as it says.
- **Accept against the scenarios.** It can reach done only when `scenarios/run` passes in full. Scenarios are Python (standard library only), run exclusively through `scenarios/run`, and are acceptance criteria approved by humans; when they fail, change the code, not the scenarios.
- **Post defects as you find them.** When code doesn't do what a confirmed design or approved scenario says, post it in one command with `./loom new defect "…" --set violates=<REQ> --set repro="…"`, then continue what you were doing.
- **Changing the engine isn't the same as using it.** Scenarios accept the workspace source; this repository's lock says "use the latest version", so the new engine is used only after it lands (the full suite runs then, once) and `./loom upgrade` cuts a new version (tag) on that landed commit.

`README.md` is an introduction for humans; no need to read it before starting.
