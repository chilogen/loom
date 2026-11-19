# 30 · Engine, lock and upgrades

## The engine doesn't live in the project

An engine version is an annotated tag in the framework repository named with the version number (`v0.3.0`), recording the date, who and the basis. A project's repository has only a one-line lock `loom.lock`: where the engine comes from, which version, which commit.

```
<source: git URL or path; "." is this repository itself> <version> <commit>     game repositories: a specific upstream version
<source> latest                                              the framework repository itself: use the latest version in this repository
<source> <commit>                                               a commit without a version
```

`./loom` is the only code in the project that doesn't follow the lock: it finds the engine by the lock and runs it. Each machine fetches by the lock once on first use, into `$XDG_CACHE_HOME/loom/<commit>/` (default `~/.cache/loom/`), one copy per commit, refetched if lost. Fetching checks the version: if upstream moved this version to another commit, it errors instead of silently switching engines. New machines, teammates and servers that get the repository use the same version. If the source is gone, machines that already fetched work as usual, and new machines can't fetch.

For principles and their why, see the framework repository's `design/project.md` "The engine doesn't live in the project; the project only records which version it uses" and `design/two-histories.md` "Versions are tags, the lock doesn't write itself".

## Ownership

| Area | Owner | Rules |
|---|---|---|
| `loom.lock` | project | which engine version is used. Changed only by `./loom upgrade` (not changed when it says latest) |
| `loom.toml` | project | which modules are enabled, module config, the ledger's settings |
| `AGENTS.md` `CLAUDE.md` `loom` `loom.generated` `.claude/agents/loom-*` `.claude/skills/loom*` `.jitr/loom/` | generated | assembled by `./loom sync`, not edited by hand; `loom.generated` lists these files |
| `.jitr/profile.yaml` `.jitr/jitr.lock` | project | the jitr profile (the rules pack `loom` by a relative source) and jitr's confirmation of the pack; tracked, so the confirmation lands with the rules it confirms. `./loom setup` writes them the first time and registers each checkout; `./loom sync` reconfirms when it rewrites `.jitr/loom` |
| `project/extensions/` | project | the project's own modules |
| Everything else | project | the scaffold the practice laid out and the project's own content, never rewritten by the engine |

## Upgrading is changing the lock

```bash
./loom upgrade --dry-run    # which version is newest in the source
./loom upgrade              # change the lock to the latest version → reassemble generated files with the new version → check
./loom upgrade --ref <version or commit>      # switch to the given version; --source changes the source
```

In the project's history, an upgrade is a one-line change to the lock, plus generated files reassembled by the new engine. It's a thing with a basis, posted: give it a deliverable per the project's practice before doing it. When upstream releases a new version, the project doesn't change until it changes its lock.

The framework repository is itself a project, and its lock is written once: `. latest`, using the latest version in this repository. If the engine in the workspace breaks, `./loom` works as usual; the new one is used only after a new version is cut:

```bash
./loom upgrade                 # cut a new version on the current commit (last number plus one; --name to name it yourself). No extra commit on main, lock unchanged
./loom upgrade --ref v0.3.0    # roll back: cut a new version pointing to v0.3.0's commit
git push origin --tags         # other machines get the tag and use it on their next run
```

Cut only on such a commit: the workspace is clean; generated files were assembled by this commit's engine (`sync --check` uses its own engine); hooks attached to `release` all pass (the framework development practice attaches "landed, its scenarios passed when it landed"). It is the same release as `./loom release <version> [<commit>]` in any project, where modules' `release` hooks are the only conditions. The basis is recorded on the tag.

## Collaboration: upstream ⇄ project

```
            Upstream Loom framework repository
         core/   modules/*
          │  ▲
 init /   │  │  contribute back: commit project/extensions/<x> upstream as modules/<x>
 upgrade  ▼  │
   Project A's repository        Project B's repository ...
   project/extensions/x
```

- New project: clone the framework repository, install the `loom` command, `loom init <dir> [--practice <practice>] [--with <capability>] [--without <capability>]`: shows the practice's relevant capabilities, applies its recommendations and overrides, lays out the selected scaffolds, and writes the explicit selection and lock. `loom init --practice <practice> --list-capabilities` only shows the catalog. The practice defaults to game-dev (dev plus the game repository scaffold); you can also give another module's name, or a module directory (which becomes the new project's own extension).
- New needs that come up in the project are first made into modules in `project/extensions/` and validated in this project; once proven general, they're contributed back upstream.
- The engine is missing a piece (you can't proceed with `./loom` alone): open a snag (SNAG), and a human decides whether to hand it upstream.
