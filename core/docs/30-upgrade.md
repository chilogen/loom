# 30 · Engine, lock and upgrades

## The engine doesn't live in the project

A project's repository has only a one-line lock `loom.lock`: where the engine comes from and which commit.

```
<source: git URL or path; "." is this repository itself> <commit>
```

`./loom` is the only code in the project that doesn't follow the lock: it finds the engine by the lock and runs it. Each machine fetches by the lock once on first use, into `$XDG_CACHE_HOME/loom/<commit>/` (default `~/.cache/loom/`), one copy per commit, refetched if lost. New machines, teammates and servers that get the repository use the same version. If the source is gone, machines that already fetched work as usual, and new machines can't fetch.

For principles and their why, see the framework repository's `design/project.md` "The engine doesn't live in the project; the project only records which version it uses".

## Ownership

| Area | Owner | Rules |
|---|---|---|
| `loom.lock` | project | which engine version is used. Changed only by `./loom upgrade` |
| `loom.toml` | project | which modules are enabled, module config, the ledger's settings |
| `AGENTS.md` `CLAUDE.md` `loom` `loom.generated` `.claude/agents/loom-*` `.claude/skills/loom*` `.jitr/loom/` | generated | assembled by `./loom sync`, not edited by hand; `loom.generated` lists these files |
| `.jitr/profile.yaml` | project | this project's jitr profile; `./loom setup` creates it only when missing, and attaches the rules pack `loom` |
| `project/extensions/` | project | the project's own modules |
| Everything else | project | the scaffold the practice laid out and the project's own content, never rewritten by the engine |

## Upgrading is changing the lock

```bash
./loom upgrade --dry-run    # which commit the source is at now
./loom upgrade              # change the lock → reassemble generated files with the new version → check
./loom upgrade --ref <commit, branch or tag>      # switch to the given version; --source changes the source
```

In the project's history, an upgrade is a one-line change to the lock, plus generated files reassembled by the new engine. It's a thing with a basis, posted: give it a deliverable per the project's practice before doing it.

The framework repository is itself a project, and its lock points to one of its own commits (source `.`), moving only to commits where all scenarios pass. If the engine in the workspace breaks, `./loom` works as usual; the new one is used only after the lock changes.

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

- New project: clone the framework repository, install the `loom` command, `loom init <dir> [--practice <practice>]`: lays out the scaffold the practice gives and writes the lock. The practice defaults to weave for making games; you can also give another module's name, or a module directory (which becomes the new project's own extension).
- New needs that come up in the project are first made into modules in `project/extensions/` and validated in this project; once proven general, they're contributed back upstream.
- The engine is missing a piece (you can't proceed with `./loom` alone): open a snag (SNAG), and a human decides whether to hand it upstream.
