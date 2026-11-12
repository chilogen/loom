---
id: REQ-18
title: Clean up branch management: the ledger records only shared facts, one commit per requirement on main, changing the lock needs no commit
status: building
priority: high
about: [ledger, session, claim, provenance, lock]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-12
updated: 2026-11-12
basis_design: f3bebc910538042b
basis_scenarios: c3b134d5022e6ae6
---

# REQ-18 Clean up branch management: the ledger records only shared facts, one commit per requirement on main, changing the lock needs no commit

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-12

Current state:
- The commits on the `ledger` branch are messy. Everyone commits to it directly, and one piece of work's half-written thoughts and changes are interleaved with other people's claims and judgments; there are also "manual edit" commits with unclear authorship, and someone even ran `filter-branch` on it (leaving `refs/original`). It looks like a branch, so humans and Agents treat it like one: checking it out, editing it by hand, rewriting it.
- Commits on main are messy too: Agents commit many times on feature branches, and humans want to fixup/squash, but rewriting shared history doesn't work when several people collaborate.
- Tracing back from code got weaker. When `sessions/` was still on main, a commit's diff had both the code and the plan and changes of the time; now blame lands on a commit with only `[REQ-xxxx]` in the message, and jumping to the ledger shows only how the requirement looks now, not how it looked then. Session IDs are only recorded on ledger commits, and REQ-2's ledger commits recorded none (`Loom-Harness: unknown`).
- Changing the lock always takes an extra commit: the lock holds this repository's own commit, and a commit can't contain its own hash. Forgetting to change it causes trouble: REQ-1's commit had the lock pointing at `29362bb` from before a rewrite, which isn't on any branch or the remote, so new machines can't fetch the engine; REQ-2 was developed on the pre-rewrite version, and when merged it undid REQ-1's changes, deleted scenario assertions and moved the lock to the equally unfetchable `a8b2ea9`, and blame on those lines shows only "The human's page should be comfortable to read" (fixed 2026-11-12: `03ac4a4` changed the lock, and REQ-2 was redone as a commit containing only the page).

What's wanted:
- The ledger records only facts others need to see right away: status, claims and orders, priority, human input (wanted, said), gates and their basis (design, scenarios). A requirement has only a handful of status changes on the ledger, reading as a clean event stream.
- How it was made (thoughts, changes, results, left undone) travels with the feature branch and merges into main together with the code.
- The ledger is no longer a branch: it lives at `refs/loom/ledger`, invisible in `git branch`, with no checked-out worktree, written only by `./loom`; when a push is rejected, the command re-runs on the latest state, so history is always a straight line.
- When a requirement is done, `./loom` squashes the feature branch into one commit `[REQ-xxxx] <title>` on main, carrying `Loom-Req`, `Loom-Ledger` (the ledger's commit at the moment it was done) and `Loom-Session` (every session the requirement went through, gathered from the ledger). Commit as often as you like on the branch; nobody's history gets rewritten. Blame a line of code, and you get the requirement text of the time, the work record of the time, and every session.
- Changing the lock needs no commit: the framework repository's lock says "the latest release tag", written once; upgrading is `./loom upgrade` cutting a new annotated tag on a commit where all scenarios pass (date, who and basis are all on the tag). Game repositories still lock a specific version.
- Humans can still browse the ledger in a directory: `.ledger/` is a read-only snapshot of the ledger (not in git), which can be opened in an editor, grepped and compared as usual; edits aren't posted and get overwritten on the next export. At the end of every `./loom` command, the ledger's commit is compared with the one the snapshot recorded, exporting only if it changed and rewriting only changed files; `./loom ledger snapshot` refreshes by hand. The snapshot states which commit it was exported from and when, and that changes go through `./loom set` / `./loom add`.
- What's delivered is a clean state: the old `ledger` branch, `.ledger/` worktree and `refs/original` are cleaned up after being moved; feature branches merged into main are deleted; the `VERSION` file and tags are two copies of the same thing, so only tags stay. When done, the repository has only main, tags and the ledger under `refs/loom/`.

Related: REQ-14 (push the ledger to the remote), REQ-11 (session locator), REQ-17 (remove checkpoint).

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-12 现在我觉得最乱的是有些AI经常容易创建出很多个commit让我觉得很乱，我都想给他们commit fixup squash 到一个commit，但是这个在多人协作的场景下就不合理了，而且当前是不是没有了git blame找到当时的session做回溯的能力 (quantuzo)
- 2026-11-12 但是账本分支上的提交还是很乱，谁都直接往上提交而且没有特性分支的概念 (quantuzo)
- 2026-11-12 也就是说你又恢复了session，你的看法是session和ledger都不可少，但是我觉得这样的话ledger的作用就降了不少，他只是一个公共的状态池了对吧，如果是这样还需要用代码分支来维护吗 (quantuzo)
- 2026-11-12 好的，起草一个需求，优先级为高 (quantuzo)
- 2026-11-12 为什么不都放在REQ18里做，都是分支管理，而且18我理解还要包含最后的分支清理，最后交付的是一个干净的状态。而且我在18的需求文档里，没有看到你刚刚做的github测试结果，他会不会在自己做一遍或者想个别的方案 (quantuzo)
- 2026-11-12 你试试github会不会拒绝 (quantuzo)
- 2026-11-12 我又发现一个问题，现在换锁还需要一个专门的commit，因为不这么做的话提交完commit就变了，但是这样感觉还是不是很好，是不是可以加一个release分支，锁指向这个release分支 (quantuzo)
- 2026-11-12 或者我们是不是可以打release tag，锁指向tag (quantuzo)
- 2026-11-12 现在最后的问题就是，ledger放到ref/loom后，我从目录中也看不到了吧 (quantuzo)
- 2026-11-12 保留只读快照，但是是每次都导出，还是说只有某些命令会导出 (quantuzo)
- 2026-11-12 这个设计落地后，会直接把ledger的分支直接移入 /ref/loom吗，这样的话是不是还是很乱，要不要先整理一遍 (quantuzo)
- 2026-11-12 我认为可以整理一遍，现在这些中间过程我看了没有那么重要，以及后面我们是不是没有一个地方能像看git tree一样看到这个视图了 (quantuzo)
- 2026-11-12 设计对，开始写场景吧 (quantuzo)
- 2026-11-12 在问一下，现在main中的commit msg还会带ledger锚点吗？如果会是怎么保证是一定合法的，如果不会后面怎么追溯。另外你觉得不会有分叉的情况合理吗，比如两个人同时在做两个需求，但是没来得及拉远端同步。以及当前跑loom board能看到仓库的账本状态吧，如果我想让它监听在0.0.0.0是什么命令，看完了要停是什么命令 (quantuzo)
- 2026-11-12 这两点补进设计和场景吧，补完还是确认，不要再找我了。但是当前这些场景，审批啥的，都是看不到的，只能在AI聊天里说是吧 (quantuzo)
- 2026-11-12 我只是担心，账本写的很冗长，我有一个地方能够偶尔看看，避免偏差，有问题我还能改配置，现在的账本设计会出现这样的情况吗？而且合理吗，当这个仓库的迭代变得很多了之后 (quantuzo)
- 2026-11-12 核心是太长了之后，这个账本还有用吗，账本是要查的虽然是一条直线，但是后面查起来方便吗 (quantuzo)
- 2026-11-12 这么做挺好的，加进去需求18吧 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
`design/two-histories.md` (on branch `feat/REQ-18-two-histories`).

- "Essence": each fact lives in only one history — what everyone needs to see right away is in the ledger, what only makes sense alongside the code is in the code; the two point at each other when merging into main and when the engine releases.
- "The ledger records only facts others need to see right away": thoughts, changes, results and left undone are the work record, written into the code tree and travelling with the branch; where entries are recorded is declared by the practice.
- "The ledger is nobody's branch, written only by `./loom`": `refs/loom/ledger`, re-running commands on the latest state; `.ledger/` is a read-only snapshot that `./loom` doesn't read; every ledger commit records the command that produced it, and when local runs ahead of the remote it replays by command on the latest state, telling the person about failures.
- "A ledger commit can say what it did" (added 2026-11-12, awaiting reconfirmation): every ledger commit carries `Loom-Id`, `Loom-Event` (the ledger's own words: new, status, claim, release, order, gate, entry, field, merge) and event details, with the existing trailers as before; queries look only at trailers, and `./loom history` can filter across deliverables by event and by person; the migration replay fills in old commits.
- "When merging into main, the two histories point at each other": on merge, squash into one commit and delete the branch, carrying the ID, ledger commit and sessions; when to merge is decided by the practice, pointers are computed by the engine; pointers only take ledger commits already pushed to the remote, and `./loom check` verifies every pointer on main.
- "Versions are tags, the lock doesn't write itself": the framework repository locks "the latest version", and upgrading = cutting an annotated tag on a commit where scenarios pass and generated files are assembled; game repositories lock a specific version plus commit; no `VERSION` kept.
- "What follows": once done, the repository has only main, version tags, the ledger and in-progress branches; the existing ledger is migrated once, replaying the old history under the new rules: keeping only what the ledger should record, dropping commits whose content didn't change, folding "manual edits" into the next write, keeping the original author, time and trailers on what remains. The ledger's history can still be viewed with tools like `git log --graph refs/loom/ledger`; by deliverable, use `./loom history`.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
New (`scenarios/todo/`, on branch `feat/REQ-18-two-histories`):
- `ledger-not-a-branch.sh`: the ledger is at `refs/loom/ledger`, not in the branch list, with no checked-out worktree; when two machines claim the same requirement at once, the later one re-runs on the latest ledger and the claim fails; the ledger history has no merge commits and no "manual edits".
- `ledger-snapshot.sh`: `.ledger/` is a read-only snapshot, not in git, stating which commit it was exported from; edits aren't posted, ./loom doesn't read it, and the next run overwrites them; when the ledger changes only changed files are rewritten; if deleted, re-export with `./loom ledger snapshot`.
- `work-record-on-branch.sh`: said and design go into the ledger; thoughts and changes go into the work record on the executor's branch (one file per requirement), invisible from other branches; `./loom show` shows both; a section's content is written via `./loom write`.
- `done-one-commit.sh`: when a requirement is done, its branch is squashed into one `[REQ-1]` commit on main, carrying `Loom-Id`, `Loom-Ledger` (reaching the design at the time), `Loom-Session` (both sessions present); the diff has the work record, and blame reaches it in one step; the branch is deleted, leaving only main; the ledger records the commit on main; forge a pointer outside the ledger, and `./loom check` calls it out.
- `lock-latest-version.sh`: the framework repository's lock says "the latest version", with no `VERSION`; no tag is cut when the scenarios don't all pass or the generated files weren't assembled by this version; upgrading cuts an annotated tag (who, when, basis), with no extra commit on main and the lock unchanged; another machine uses it once it gets the tag; rolling back is cutting a new version pointing to an old commit.
- `ledger-offline-replay.sh`: two machines each write several times offline, once racing for the same claim; after sync the remote is a straight line, the different requirements from both sides are there with authors and times unchanged, and the losing claim isn't posted and the person is told; ledger commits record `Loom-Command`.
- `ledger-migrate.sh`: migrating an old-style ledger: moved to `refs/loom/ledger`, with the old branch, worktree and `refs/original` gone; after replay there are no "manual edit" commits or commits changing only work records, and the author, time and provenance of judgments are intact; thoughts and changes move to the requirement's branch.
- `ledger-trailers.sh` (added 2026-11-12, awaiting approval): every ledger commit carries `Loom-Id` and `Loom-Event`; gate judgments can be listed from trailers alone (which deliverable, who, with basis), and setting priority doesn't count as a gate; `./loom history --event` and `--by` can filter across deliverables.
- `ledger-migrate.sh` gains one item (awaiting re-approval): during replay old commits get `Loom-Id` and `Loom-Event` added.

Rewrites of approved ones (same names in `scenarios/todo/`, replacing the originals when implemented):
- `framework-own-engine.sh`: the lock goes from "one of its own commits" to "the latest version", and changing the lock becomes cutting a new version.
- `engine-by-lock.sh`: a game repository's lock also records the version; new versions come from tags, not `VERSION`; added: if upstream moves a version to another commit, fetching reports an error.
- `requirement-to-done.sh`: a section's content is written via `./loom write`, not by editing ledger files; after starting, work happens on the requirement's branch.
- `one-task-one-commit.sh`: approach and evidence are written via `./loom add` in the task's workspace; added: the task's commit carries `Loom-Id` and `Loom-Ledger`.
- `practice-swapped.sh`: the body is written via `./loom write`, not by editing ledger files.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
