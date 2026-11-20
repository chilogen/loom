# game-dev — making a game on dev

A game is made the way any software is made with dev: one thing is one requirement, its design confirmed and its scenarios approved by a human, landed on main as one commit once the project's acceptance passes. game-dev adds only what a game repository starts with:

- `game/` and `assets/`, the code and the assets;
- `project/vision.md`, the basis for every value judgment, written with the human in the getting-started conversation;
- a README for humans, in terms of requirements.

It declares no work item, gate or role. What a game project checks before landing (tests, a headless run, a performance capture) is its own acceptance: `[module.dev] verify` in `loom.toml`.

Game production capabilities are optional modules on dev, each enabled on its own (`./loom enable <name>`): `prototype`, `playable-acceptance` (independent pre-merge play of exact candidates), `playtest-kit` (post-main human exploration, feedback triage and the release condition), `asset-pipeline`, `perf-budget`, `release-assets`. Enabling `playable-acceptance` deliberately adds its gate to every requirement; the others add no unrelated requirement step.

`examples/` is a small game written as requirements: one done, one waiting on a human, one wanted, one dropped. Its `requirements/` is what a ledger holds; the framework's acceptance (`scenarios/run`) builds an example repository from it.
