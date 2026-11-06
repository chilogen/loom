# branching — one branch per thread

> **State belongs to the ledger, output goes through branches.** How far a thread has got is written in the ledger; a branch only carries this thread's output (prototype, design data, code). So one trunk is enough.

```
main ◀──────────── thread/THREAD-0001-dash-parry ◀── task/TASK-0003-…   (one worktree per parallel task)
 │   ./loom finish          prototype + spec data + production code      ./loom finish
 │
 ├── task/TASK-0007-…        tasks only from feedback (fixing a batch of to-fix, infrastructure): straight from main, back to main
 └── tag v0.1 ◀── a build that's been playtested, fully triaged, with no critical feedback
```

| Branch | From | Merges into | `./loom finish` checks |
|---|---|---|---|
| `thread/<thread>` | main | main, setting the thread to `done` | thread finalized (`production`); its tasks all `done` and merged; `verify` passes |
| `task/<task>` | its thread's branch (if the thread is merged into main, or the task comes only from feedback: main) | same as left | task `done` (passed review); fix tasks have exactly one commit per FB; `verify` passes when going back to main |

There are no branches without a deliverable: every commit carries an ID, and every task has a basis (a finalized thread, or triaged feedback). Infrastructure changes like framework upgrades and CI are tasks too (`lane=infra`), first recorded as feedback with `./loom report`. `./loom check` checks that every commit on main maps to a deliverable ID.

**Fix batches**: a task can bundle several to-fix FBs. One commit per FB, with the commit message `[TASK-0007] FB-2 <description>`; after a review sends it back, rework with `git commit --fixup <that commit>`, and `./loom finish` first folds them in with `rebase --autosquash`, then checks each FB maps to exactly one commit. A review can pass partially: `./loom pluck TASK-0007 BUILD-0003#FB-2 --why "…"` removes that FB's commit and sends the FB back to to-fix; the rest merges as usual.

**Team conventions**: if a branch changed files in core config `conventions` (`project/AGENTS.project.md`, `tech-stack.md`, project extension rules), `finish` requires a human-filled `convention_by` on the deliverable.

**What's on main = what has gone through production and can produce a build.** Builds come only from main (the `build:ready` hook); versions are tags on main.

## Commands

```bash
./loom start THREAD-0001                     # switch to this thread's branch (prototype and spec data are all here)
./loom start TASK-0003 --as implementer-2 --worktree   # claim + create branch + separate worktree (.worktrees/TASK-0003/)
./loom finish TASK-0003                      # after review passes: merge into its thread
./loom pluck TASK-0007 BUILD-0003#FB-2 --why "…"   # pull a failing item out of a fix batch
./loom finish THREAD-0001                    # once all tasks are done: merge into main, thread → done
./loom drop THREAD-0004                      # a thread the human dropped: the branch is archived as tag archive/…, then deleted
./loom branches                              # in-progress branches and how far behind main
./loom release 0.1 BUILD-0002                # build → version tag v0.1
```

Merge conflicts are always handled the same way: on **your** branch, `git merge <target>`, resolve, commit, then `finish`.

## Rules

See `rules/`: each file's title and body are the explanation (`./loom modules` lists the titles). `trunk` and `commit-id` are self-contained, sharing `rules/_lib/gitsteps.py`; `code-branch` needs to read the ledger, so it calls out to `./loom branch-guard code`.

## Configuration (`[module.branching]` in `loom.toml`)

`main` (the trunk name), `remote`, `push`, `worktrees` (default `.worktrees`), `verify` (the test command run before merging into main), `prepare` (run in the worktree after `start`).
