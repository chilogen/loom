# AGENTS.md

This is the **Loom framework repository**, not a game project. You're developing the framework itself: the engine `loom.py` `loomkit/`, the skeleton `core/`, modules `modules/`.

- Read `README.md` first (directory, two sets of rules, maintainer rules); designs to implement are in `ROADMAP.md`.
- Framework development rules are in `.jitr/units/`, delivered by jitr when you hit a boundary; the rules in each module's `rules/` are for game repositories and don't apply here.
- Verification: `python3 loom.py --root core/examples check`; end to end with `python3 loom.py init <temp-dir>`, then run `./loom check` and `./loom sync --check` inside.
- Record one line under the version at the top of `CHANGELOG.md` for every change; remove an item from `ROADMAP.md` once implemented.
