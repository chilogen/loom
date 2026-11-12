# AGENTS.md

This is the **Loom framework repository**, and it's a Loom project itself. The engine `loom.py` `loomkit/`, `core/` and `modules/` at the repository root are this project's product; `./loom` runs the engine version locked in `loom.lock`, regardless of the source being edited in the workspace.

- **To take work, ask `./loom next`.** One thing is one requirement (`REQ-`): `./loom order <ID> --as developer` takes it (that is the claim); it contains the design sections it points to, and nothing else needs reading first. Fixing a small problem doesn't need a requirement.
- **Judgment belongs to humans.** The design needs human confirmation and the scenarios human approval before building can start; which goes first is also decided by humans. No design or scenarios yet: write them into that section of the requirement and stop to show a human.
- **No need to memorize rules.** jitr puts each rule in front of you the moment you hit a boundary; do as it says.
- **Accept against the scenarios.** It can reach done only when `scenarios/run` passes in full. Scenarios are acceptance criteria approved by humans; when they fail, change the code, not the scenarios.
- **Changing the engine isn't the same as using it.** Scenarios accept the workspace source; which version this repository itself uses is decided by the lock, and the lock is changed with `./loom upgrade` only after all scenarios pass and you commit.

`README.md` is an introduction for humans; no need to read it before starting.
