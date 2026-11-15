# 40 · Branches, ledger and assets

In one sentence: **state belongs to the ledger, output goes through branches, large files go through Releases.**

## 1. Three kinds of things, three ways of storing them

| Thing | Examples | Stored in | Why |
|---|---|---|---|
| **Shared state** | thread, task, build, decision | the shared ledger `refs/loom/ledger` (not a branch; read-only snapshot at `.ledger/`) | everyone, every Agent and every branch sees **the same copy**; you never see a different state because of which branch you're on |
| **Output** | Prototype code, design data, game code, tools, asset manifest | One branch per thread, into main when the thread closes | Output travels with the thread, entering the trunk only once the thread is woven |
| **Large files** | textures, audio, models, video, build packages | GitHub Releases (or a shared directory) | git isn't suited to them, and LFS costs money |

## 2. Branches: one per thread

```
main ◀──────── thread/THREAD-1-dash-parry ◀── task/TASK-1-…  task/TASK-2-…   (in parallel, one worktree each)
 │  ./loom finish     prototype + design/ values + production code      ./loom finish (after review passes)
 │
 ├── task/TASK-4-…    tasks only from feedback (a batch of to-fix, infrastructure): from main, back to main
 └── tag v0.1            a build that's been playtested, fully triaged, with no critical feedback
```

How far a thread has got (prototype, finalized, production) is recorded by the ledger, with no need to record the same thing again in git with "design mainline / development mainline / release branches". **What's on main = what has gone through production and can produce a build**; builds come only from main, and versions are tags on main.

| Branch | From | Merges into | `./loom finish` checks |
|---|---|---|---|
| `thread/<thread>` | main | main, thread → `done` | thread finalized; tasks all `done` and merged; `verify` passes |
| `task/<task>` | its thread's branch (if the thread is merged into main, or the task comes only from feedback: main) | same as left | task `done`; squashed into one commit on merge |

**Every commit has an ID, every task has a basis.** There are no branches without a deliverable: a task's basis is only a finalized thread or triaged feedback (`BUILD-x#FB-n`). Bugs, small changes a human asks for in passing, infrastructure needs, problems an Agent runs into — all are first recorded as feedback with `./loom report "<symptom>"`, and once triaged as to-fix, planning bundles them into tasks (framework upgrades, CI and the like use `lane=infra`). `./loom check` checks that every commit on main maps to a deliverable ID and every task has a basis.

**One task, one commit.** Commit as often as you like on a task branch; `./loom finish` squashes it into one commit `[TASK-7] <title>` and merges it; tracing back from a line of code lands on this task. A task may bundle several to-fix items; if one fails review, the whole task is sent back.

**Team conventions need human confirmation.** If a branch changed files in core config `conventions` (`project/AGENTS.project.md`, `project/tech-stack.md`, project extension rules), `finish` requires a human-filled `convention_by` on the deliverable.

```bash
./loom start THREAD-1                              # ideation: switch to the thread's branch; prototypes go in prototypes/THREAD-1-*/
./loom start TASK-3 --as implementer-2 --worktree  # production: claim + branch + worktree (.worktrees/TASK-3/) + prepared environment
./loom finish TASK-3                               # merge into the thread after review passes
./loom finish THREAD-1                             # close the thread: merge into main
./loom drop THREAD-4                               # a thread the human dropped: archived as a tag, then the branch is deleted
./loom branches                                       # in-progress branches
./loom release 0.1 BUILD-2                         # build → version
```

**Claims expire but are never released automatically.** If the claimant's traces — the task's last write in the ledger, the last commit on the task branch, uncommitted changes in the worktree — haven't updated for longer than `stale_after_hours` (core config, default 2), `./loom next production` lists the task as "suspected interrupted". It might just be running a slow build, so it isn't reclaimed automatically; the dispatcher sends a new implementer with `./loom start TASK-x --as <new-name> --worktree --takeover` to take over: it reuses the original worktree, logs a line "taken over from whom" in `## Progress`, and lists the predecessor's progress, commits and uncommitted changes. Claims that haven't timed out refuse takeover.

`start` prepares the worktree on the spot after checking out, not relying on the Agent remembering: it first runs each module's `workspace:ready` hook (release-assets pulls assets), then `[module.branching] prepare` in `loom.toml` (the project's dependency install, engine import, etc.). If any step fails, `start` fails; repeating `start` redoes the preparation.

Merge conflicts are always handled the same way: on **your** branch, `git merge <target>`, resolve the conflicts, commit, then `finish`. Out-of-bounds operations are blocked on the spot by the branching module's rules (listed by `./loom modules`).

## 3. The shared ledger

- The ledger is the history `refs/loom/ledger` in git, not a branch: invisible in the branch list, with no checked-out worktree, written only by `./loom`. `./loom setup` creates it or fetches it from the remote. All worktrees on the same machine share this one copy.
- `.ledger/` (already in .gitignore) is a read-only snapshot for humans to browse, with a README stating which ledger commit it was exported from; `./loom` never reads it, edits aren't posted, and the next run overwrites them. If deleted, re-export with `./loom ledger snapshot`.
- Every `./loom new / set / claim / add / write` is one commit on the ledger (who, when, what changed — a natural audit record), pushed automatically. Commit messages hold only English and identifiers (such as `TASK-3 add approach (alice)`), and trailers state what it did: which deliverable it wrote (`Loom-Id`), which kind of event (`Loom-Event`: new, status, claim, order, gate, entry, section, field…) and details (`Loom-Entry`, `Loom-Gate`, `Loom-Basis`, `Loom-Status`). The author is the git user; source references come from the caller's available metadata, not identity authentication. Trailers record the harness (`Loom-Harness`, detected from the environment variables adapters declare, or `LOOM_HARNESS`), the available session ID (`Loom-Session`), `LOOM_AGENT` (the order's role when an order was taken), `LOOM_GATE_BY` when passing a gate on a human's behalf, and the provenance of human judgments `Loom-Source` (by-hand / by-proxy). Claude and Codex detection works without generating their configuration files; unrecognized or ambiguous sources stay `unknown`. Order tokens are also in the ledger (`orders/<ID>.<role>.json`, one file per order), so taking the same order across machines is atomic too. New orders return and store `issued_from` with the initial harness and optional session; later writes record their own source, and old orders without this snapshot remain usable. Offline replay retains the original source metadata and initial order reference, including unavailable sessions.
- `./loom history <ID>` / `./loom history --since <date>` combine ledger commits and code commits into one timeline, showing each ledger row's harness and available session. Consecutive entries of the same kind fold only when their posting sources also match; `--event gate` and `--by <person>` filter the ledger across deliverables. `./loom checkpoint` at session wrap-up lists the deliverables this harness/session pair wrote and the reconciliation list; with only an explicit session it matches that session alone, and without a session it lists this author's recent writes. It writes nothing to the ledger. Loom stores and displays conversation identifiers; it does not read or reopen chats, infer individual subagents, or distinguish a human terminal from an unsupported tool.
- **Claims across machines are atomic**: a write means running this command on the ledger's latest state; a rejected push means someone wrote first, and loom re-runs it on the new latest state (and then finds the task already claimed by someone else). The ledger's history is a straight line, with no merge commits.
- A section of free text (body) is written with `./loom write <ID> <section>`, content from stdin, replacing the whole section.
- The board is `./loom board` (`--write` writes BOARD.md at the ledger root).
- `pipeline/` mentioned in the docs always means `pipeline/` in the ledger (the snapshot is at `.ledger/pipeline/`).
- Deliverables change only through `./loom` (rule `loom.ledger-cli`).

## 4. Assets (not in git, no LFS either)

```
In git: assets.manifest          In GitHub Releases (asset repository):
  <sha256> <size> assets/sfx/parry.wav     loom-blobs-3f/  3f9a… (the file name is the content hash)
  <sha256> <size> assets/art/hero.psd      loom-blobs-a0/  a07c…
```

- **Manifest in git, files in Releases**. The manifest has one asset per line, travels with branches and merges with merges — asset versions always match code versions; a conflict happens only when two branches change the same asset (a real conflict a human needs to decide).
- Files are stored by content hash: the same file is stored only once, old versions can always be retrieved, and switching back to any past commit gets the assets of that time.
- How it works:
  ```bash
  ./loom assets status        # added / changed / needs pulling
  ./loom assets push          # upload added and changed ones, update the manifest → commit it with the code
  ./loom assets pull          # pull per the current branch's manifest (runs automatically after switching branches)
  ```
- Which files count as assets is decided by `[module.release-assets] track / keep` in `loom.toml`; they're written into `.gitignore`, and `./loom check` blocks large files committed to git by mistake.
- **Build artifacts** also go to a Release: `./loom assets publish --build BUILD-7 game.zip` creates a prerelease `build-<version>` in the game repository for playtesters to download directly; the link is written back into the BUILD document.
- Suggest creating a separate empty repository as the asset repository (`repo = "you/my-game-assets"`), so the game repository's Releases page isn't flooded with storage shards.
- Without GitHub, `backend = "dir"` can point to a NAS or a cloud-synced directory.

## 5. Working with GitHub and CI (suggested)

- Protect `main` on GitHub: forbid pushing ordinary commits directly. loom's merges carry an `[ID]` prefix, which `./loom check` audits.
- CI runs `./loom check` and builds after every merge into main; after a successful build, `./loom new build "$VERSION" --from <thread…> --set commit=$GIT_SHA`, `./loom assets publish --build <BUILD-ID> <artifact>`, then the integration Agent completes the body and sets `ready` (triggering the `build:ready` hook, such as the performance budget).
- Scheduled `./loom board --write`: open the `ledger` branch on GitHub, and the home page is the board.
