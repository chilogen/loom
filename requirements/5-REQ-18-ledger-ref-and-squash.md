---
id: REQ-18
title: Clean up branch management: migrate the old ledger once, rewrite main, drop zero-padding from IDs
status: done
priority: high
about: [ledger, session, claim, provenance, lock]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-12
updated: 2026-11-13
basis_design: b0952ef4e3af117d
basis_scenarios: 4999f8af5c1ee00d
depends_on: [REQ-20, REQ-21, REQ-22, REQ-14]
merged: main@a8a9eedf68ca
---

# REQ-18 Clean up branch management: the ledger records only shared facts, one commit per requirement on main, changing the lock needs no commit

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Split on 2026-11-12 (agreed by quantuzo): doing it all at once was too big, and the previous implementation was withdrawn entirely. Split into REQ-20 (versions are tags, the lock doesn't write itself), REQ-21 (the ledger is nobody's branch, commits carry trailers), REQ-22 (the two histories point at each other), with offline replay folded into REQ-14. Only the last step stays here: once they're all done, clean the repository into a tidy state — migrate the old ledger once under the new rules, rewrite main, drop zero-padding from IDs. Below is the full description from before the split; for each part, the split-out requirement governs.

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
- 2026-11-12 当时有前导零是为了能够在目录中看到排序结果是吧，但是现在前导是优先级，这个序号好像不是那么重要了，直接去掉前导零是不是就好 (quantuzo)
- 2026-11-12 首先主干的提交现在还不不稳定，我们是可以覆盖的，这次req18中就有整理分支的需求，顺便整理main也是可以接受的，我觉得可以去掉前导前导零，要么把前导零的位数扩大一些 (quantuzo)
- 2026-11-12 现在req18是不是太大了，需不需要拆分需求实现呢？还是你有信心能在一个需求中做完 (quantuzo)
- 2026-11-12 拆吧，听你的，另外各个需求的设计确认和场景批准我现在直接同意，你不要问我了 (quantuzo)
- 2026-11-12 是误删，另外你刚刚在设计需求的时候，考虑了兼容性，比如要兼容REQ0001，这次不需要保留任何兼容性，目标是彻底干净，main我都允许你重建了你还怕什么，刚刚新建的这几个需求优先级都是高，要先做，包括18，但你不要认领，如果已经认领恢复一下，我将在另一个干净的会话中开始实现。 (quantuzo)
- 2026-11-12 加到REQ 0021中，另外我希望ledger记录都是英文，以后也不要出现中文 (quantuzo)
- 2026-11-12 不需要，我允许AI实现完成后直接强推，不要问我 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
`design/two-histories.md` "What follows":
- The existing ledger is migrated once: replay in the order of the old history, keeping only what the ledger should record, dropping commits whose content didn't change, folding "manual edits" into the next write; what remains keeps the original author, time and trailers, with missing `Loom-Id` and `Loom-Event` added per the command of the time, and title and trailer values rewritten into English and identifiers (`Loom-Source: 代述` → `by-proxy`), so after replay the ledger's commit messages have no Chinese. Work record entries move to their branch (finished ones to main); the old `ledger` branch, `.ledger/` worktree and `refs/original` are deleted.
- IDs not zero-padded: written `REQ-18`, no longer padded to four digits. The migration is the only time rewriting the ledger and main is allowed, and IDs are changed uniformly in it: during ledger replay, in main's commit titles as main is rewritten, and by renaming in-progress branches. No compatibility kept: `./loom` doesn't accept padded forms.
- Once done, the repository has only main, version tags, the ledger under `refs/loom/` and in-progress branches.

The other principles were split into REQ-20 ("Versions are tags, the lock doesn't write itself"), REQ-21 ("The ledger is nobody's branch", "A ledger commit can say what it did"), REQ-22 ("The ledger records only facts others need to see right away", "When merging into main, the two histories point at each other"), and REQ-14 (offline replay).

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
`scenarios/todo/`:
- `ledger-migrate.sh` (deleted together with the migration command after the migration, per quantuzo's decision: there's only one place developing, and nowhere else needs migrating): migrating an old-style ledger: moved to `refs/loom/ledger`, with the old branch, worktree and `refs/original` gone; after replay there are no "manual edit" commits or commits changing only work records, the author, time and provenance of judgments are intact, and `Loom-Id` and `Loom-Event` are added; thoughts and changes move to the requirement's branch; zero-padding is dropped from IDs, leaving one form in the ledger, main commit titles and in-progress branch names; ledger commit messages have no Chinese characters.
- `id-no-padding.sh`: a new requirement is called `REQ-1`, likewise in ledger file names and commit messages; the form padded to four digits isn't accepted, with no compatibility kept.

Rewrites of approved ones: zero-padded IDs in all scenarios (requirements, threads, tasks etc., about 30 files) changed to unpadded, only the notation changed.

## Thoughts <!-- @thoughts -->
<!-- Why it was done this way; approaches considered and dropped, and why; unverified assumptions. ./loom add <ID> thought text="…" by=<who> -->

## Changes <!-- @changes -->
<!-- What changed, written as behavior (how it was, how it is now), not a copy of the diff. ./loom add <ID> change text="…" -->

## Results <!-- @results -->
<!-- What was verified. "All scenarios pass" is recorded by the program on entering "done". ./loom add <ID> result text="…" -->

## Left undone <!-- @left -->
<!-- What's left undone, undecided or uncertain. Before done, each must be resolved or given a destination — another requirement. ./loom add <ID> left text="…" -->
