# 30 · Upgrades and collaboration

## Ownership

| Area | Owner | Rules |
|---|---|---|
| `.loom/` | upstream framework | **read-only** inside the project. Replaced wholesale on upgrade |
| `loom.toml` | project | which modules are enabled, module config, upstream address |
| `loom.lock` | generated | installed version, migrations run, list of generated files. Committed to the repository |
| `AGENTS.md` `CLAUDE.md` `loom` `.claude/agents/loom-*` `.claude/skills/loom*` `.jitr/loom/` | generated | assembled by `./loom sync`, not edited by hand |
| `.jitr/profile.yaml` `.jitr/units/` | project | this project's jitr profile and its own rules; `./loom setup` creates them only when missing, and attaches the rules pack `loom` |
| `project/` `pipeline/` `prototypes/` `design/` `game/` `tools/` `assets/` | project | never rewritten by the framework (except migration scripts, see below) |
| `project/extensions/` | project | the project's own modules |

Because the boundaries are clear, upgrades never conflict with game content.

## Upgrades

Upgrading is an infrastructure change, a task with a basis like any other change (`lane=infra`):

```bash
./loom report "Upgrade Loom" --said-by <human> --suggest to-fix      # the human wants an upgrade: triaged on the spot
./loom new task "Upgrade Loom" --from BUILD-x#FB-n --set lane=infra
./loom start TASK-x --as <you> --worktree                      # enter the worktree in the output
./loom upgrade --dry-run    # see what's new: version, upstream commits in the meantime, new modules, pending migrations
./loom upgrade              # run: replace .loom/ → run migrations → sync → check
./loom modules              # see the newly added modules
./loom enable <name>        # enable as needed
git commit -am "[TASK-x] FB-n upgrade Loom"                     # after review passes, ./loom finish TASK-x
```

The upstream address is configured in `[upstream]` in `loom.toml` (a git URL or local path), or given temporarily with `--source` / `--ref`.

If `.loom/` has local changes, the upgrade refuses:
- Project customizations → move to `project/extensions/`;
- General improvements → commit upstream first, then upgrade to get them back;
- Sure you want to discard → `--force`.

## Migration (evolution of the deliverable format)

When upstream changes **the format of project data** (new template sections, renamed fields, renamed statuses, directory changes), it must also provide a migration script `migrations/NNNN-<description>.py` upstream (at `.loom/migrations/` once installed in a project):
- Run as `python3 -I <script> <project-root>`; exit code 0 means success;
- Must be **idempotent** (running it repeatedly has no side effects);
- Migrations already run are recorded in `loom.lock` and won't run again.

## Collaboration: upstream ⇄ project

```
            Upstream Loom framework repository
         core/   modules/*
          │  ▲
 init /   │  │  contribute back: commit project/extensions/<x> upstream as modules/<x>
 upgrade  ▼  │
   Game A repository         Game B repository ...
   project/extensions/x
```

- New game: clone the framework repository, install the `loom` command, `loom init <dir>`: the framework goes into `.loom/`, the project scaffold is laid out, and `[upstream]` points back to the framework repository. The framework repository itself isn't a game project, and its own development rules don't go into game repositories.
- New needs that come up in the game are first made into modules in `project/extensions/` and validated in this project; once proven general, they're contributed back upstream.
- Rules for upstream maintainers are in the framework repository's `README.md`.
