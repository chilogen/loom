# Loom roadmap

Changes designed and settled but not yet implemented. Delete an item once implemented, writing the result into `CHANGELOG.md` and the sources that get generated out (`core/AGENTS.base.md`, `*/agents/`, `*/skills/`, `*/rules/`, command output), and sync `core/docs/` too. The CHANGELOG records what's done; this only records what's designed but not done.

Follow the repository's existing constraints when implementing: built from scratch, no migrations, no compatibility kept (`.jitr/units/loom-dev.from-scratch.md`); Python files no more than 500 lines; `python3 loom.py --root core/examples check` must pass, with the examples updated along.

## General principles

1. **Facts live in one place only**: the ledger plus git, shared by the team. The harness's local data (conversation logs, personal memory) is private and disposable, never a dependency.
2. **Agents in game repositories don't read `.loom/`**: a solution must land in the channels of AGENTS.md, command output and errors, role definitions, jitr rules, and `loom set` entry conditions. Writing it only into docs doesn't count as landing it.
3. **Judgment belongs to humans**: commands don't make judgments for humans, but their output gives the criteria and the default handling, and the default is "if you can't tell, hand it to a human".
4. **What can be computed isn't written**: views, changelogs and audits are all generated from existing data.

## To implement

None yet.
