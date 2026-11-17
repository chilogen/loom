## The Loom framework repository

This repository is itself a Loom project. The engine `loom.py` `loomkit/`, `core/` and `modules/` at the repository root are this project's product; `./loom` runs the engine version locked in `loom.lock`, regardless of the source being edited in the workspace.

- **Scenarios are Python** (standard library only), run exclusively through `scenarios/run`, and approved by humans; acceptance is `scenarios/run` passing in full. A long design goes into `design/`.
- **Changing the engine isn't the same as using it.** Scenarios accept the workspace source; this repository's lock says "use the latest version", so the new engine is used only after it lands (the full suite runs then, once) and `./loom upgrade` cuts a new version (tag) on that landed commit.

`README.md` is an introduction for humans; no need to read it before starting.
