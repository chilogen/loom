---
id: REQ-5
title: Several orders running at once
status: done
priority: high
about: [driver, order]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-12
updated: 2026-11-16
depends_on: [REQ-27]
basis_design: 259edb8dbf53123b
basis_scenarios: d259e8cc94fce1dc
merged: main@e6037d1dff2d
---

# REQ-5 Several orders running at once

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
The human starts development in the current coding harness conversation. The AI takes an order; Loom prepares or reuses the item's worktree and returns its path, and the AI continues there. Different items develop separately, each item reuses one workspace, and caller drafts remain undisturbed. The default is the main checkout's sibling ../<project-name>_worktree/<ID>/, or ../loom_worktree/<ID>/ for this repository.

Completion uses one shared file lock to serialize checking, full acceptance, landing and completion registration. Accept waiting at completion rather than adding a parallel-verification publication protocol. Other items can still post progress and take orders during acceptance. Failures preserve the workspace for the AI to handle, without an automatic recovery system or concurrent-release feature.

Remove loom run's development orchestration entry. Keep next, orders, human judgments, takeover, review and landing. Retain the current acceptance-change practice without a new process; game collaboration changes and acceptance speed remain with their existing requirements.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 但是现在你搞不清需求28和需求5的关系，后面有没有可能真的需要需求5的worktree以及有可能有重复建设呢 (quantuzo)
- 2026-11-15 好的，帮我开一个独立的subagent，尽可能的给他同步需求背景，让它一起一次性做完需求28和需求5的设计 (quantuzo)
- 2026-11-15 关于第一点，我想了下可能不需要考虑这么多，因为开始需求开发，在worktree里进行落地，已经是一个通用的开发时间，之前在没有任何约束仓库中进行需求开发时，codex claude等各类coding cli都能完成创建worktree，并在worktree中开发的动作，也许我们并不需要实现，底层coding harness都已经有这个机制了，你可以深度调查一下 (quantuzo)
- 2026-11-15 loom run不是没有完整的并行开发流程，我是觉得这个是一个开发编排，有点像是在用langgraph等框架，做一个claude code等通用coding cli的工作，有点多余了，当前所有的开发流程都是在现有的claude codex等cli中执行，而且也定义了需求设计场景设计的顶层开发流程，执行的很好，整个loom run都可以直接去了，免得之后持续往里面叠加内容，使得整个项目引入不必要的复杂度 (quantuzo)
- 2026-11-15 你这个合入锁，是在哪里检查呢？我们是有一个专门合并的命令还是流程吗 (quantuzo)
- 2026-11-15 好的，那只剩worktree切换那个问题了，剩下两个我都同意，再给我解释一遍 (quantuzo)
- 2026-11-15 但是第一步，harness凭什么会创建worktreeA，正确的交互路径不是我跟harness ai说开发需求，他调用loom order，loom完成worktree初始化，loom返回信息说开发在某个worktree进行，然后harness ai执行内置的worktree切换和会话切换吗 (quantuzo)
- 2026-11-15 可以的，我们的需求终于聊明白了，推进需求设计和场景设计吧 (quantuzo)
- 2026-11-15 你的意思是有些旧验收已经不需要了？因为我们会去掉run命令？要不要创建一个archive目录，以及我们现在没有废弃某个验收的路径吧。你刚刚是在直接改场景？这好像是一个违法操作，没有经过批准（我不知道，瞎说的） (quantuzo)
- 2026-11-15 你刚刚的改动放到了哪，我都没看见你的改动提交，以及有20个场景，是不是太多了 (quantuzo)
- 2026-11-15 所以我们需要一个迁旧场景的流程吗？其实之前也出现过新的需求和FIX导致旧的场景不过的情况，但都是在实现验收过程中发现，我允许修改，然后在实现Agent中直接进行了修改，然后合并。这个问题在并行开发情况下可能会更严重，互相改验收场景就矛盾了，但是确实也存在只有在开发完成之后才能发现场景不符的情况。另外11个我感觉还是有点多，比之前的需求多多了，是整个需求太复杂了吗 (quantuzo)
- 2026-11-15 验收变更流程不需要了，我觉得现在就很好，关于需求5现在范围偏大的问题，我感觉是你想复杂了，基本上只是git 命令的组合，单独做的话一个小脚本都能搞定，你的方案里复杂度到底在哪
- 2026-11-15 简化一下需求5的方案吧 (quantuzo)
- 2026-11-15 我有一个问题，默认位置是主工作区的.worktrees/<ID>/，和放在 ../loom_worktree哪个更好 (quantuzo)
- 2026-11-15 可以，换成../loom_worktree，还有为什么这个设计和场景都是中文的，之前都是英文版本 (quantuzo)
- 2026-11-15 预计会更新迁移哪些旧的场景 (quantuzo)
- 2026-11-16 这些场景我都同意，刚刚那个req5support我也同意你的说法 (quantuzo)
- 2026-11-16 我不是说reqsupport同意你的说法，你不是想把它删了吗 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 How does a requirement get its own worktree: an option on REQ-27's ./loom enter, or worktrees designed into enter from the start? → an option on enter: ./loom enter <ID> --worktree, added on top of REQ-27; REQ-27 stays one workspace (quantuzo). Superseded by Q-2.
- [x] Q-2 Does default workspace preparation by order replace Q-1's optional --worktree approach, with the AI continuing there through its harness, loom run removed, and acceptance/landing coordinated inside the completion entry? → Yes. quantuzo agreed to these responsibilities and asked for the design and scenario proposals. This supersedes Q-1's optional-worktree interaction; it authorizes drafting, not approval of the new complete design or scenarios (quantuzo).

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
This is the simplified design proposal requested by quantuzo. The complete design and the scenario proposals still await their respective approvals; implementation has not started.

### Develop separately, complete in sequence

Each order has a definite code workspace. Different work items develop in their own worktrees and share the project's ledger. Loom supplies orders, locations, judgments and the completion entry; the existing coding harness owns sessions and execution. Acceptance and landing queue when work is submitted for completion.

Why: separate directories support concurrent development; serial completion protects the target branch using ordinary Git and ledger operations.

### order prepares and returns a workspace

The human asks the current AI to develop an item; the AI calls `./loom order <ID> --as <role>`. For a kind declaring a merge branch, Loom locates that branch's existing worktree, or creates one from the target branch's committed version. The default is a sibling of the main checkout: `../<project-name>_worktree/<ID>/`, which is `../loom_worktree/<ID>/` for this repository. Compute it from the main checkout, never from the caller's current directory. Reuse registered existing locations, including harness-created worktrees and older work in the original checkout; changing the default does not move existing work. Git registration is the authority, without a separate directory database.

Prepare in the target directory using its lock and configuration and the existing workspace:ready hook. A preparation failure, occupied path or dirty work requiring attention preserves the files, names the location and claims nothing. Check existing ownership and issue the order under the existing claim rules after preparation; competing callers for one item obtain at most one valid new order. Keep existing order fields and return the absolute workspace path and branch. Kinds without a merge declaration retain their existing behavior and return their actual location.

Do not move or copy the caller's checkout, index or unfinished files for another work item. The AI enters the returned location using its harness, or directs tool cwd/file paths there; subsequent Loom commands run there too. Loom does not replace the session, inject parent-process environment or add a new path guard.

Why: preparing a place to work belongs to taking the order; the AI takes it and continues at the returned location.

### enter updates the same workspace

`./loom enter <ID>` uses the same locate/create operation and reports the path without claiming work or switching the caller's checkout. Retain REQ-27's rebase behavior: name the workspace and conflicted files, let the AI edit them and rerun enter, and let --abort restore that workspace's branch. Preserve unfinished work; allow it when no rebase is needed, otherwise refuse and explain.

Why: keep the existing Git update and conflict recovery path without adding a workspace lifecycle system.

### completion holds one lock through acceptance and landing

The entry remains `./loom set <ID> status=<merge.at>`, such as done or fixed. All local worktrees use the same operating-system file lock in the Git common directory. Acquire it before checking the item's workspace, branch, judgments and dependencies. If its branch does not contain the latest target commit, request enter first rather than landing an unchecked combination.

Hold this lock while running full required acceptance. After it passes, confirm the source has not changed and the order and completion conditions remain valid, then squash the work into the target with its existing work record and Git/ledger pointers, and record completion after a successful landing. Acceptance failure retains the unfinished status and work and returns complete failure details. The lock covers checking, acceptance, landing and completion registration; other completions wait and recheck their base after acquiring it.

The completion lock is distinct from the ledger write lock. Long acceptance does not hold the ledger write lock: other work can post progress and take orders. Ledger locking remains short, for actual checks and postings. Acquire the completion lock before any short ledger transaction, never wait in the opposite order. The operating system releases the file lock on normal exit, failure or process termination.

An interruption or Git/ledger failure reports the problem and preserves existing files and commits; the AI inspects the state and handles it through the existing tools. This requirement adds no persistent transaction journal, automatic continuation or guarantee of recovering arbitrary intermediate states.

Why: accepting a queue for completion avoids a separate protocol for verification outside the lock and publication inside it.

### remove run and keep the remaining boundary small

Remove the entire loom run dispatcher, launch-configuration semantics, LOOM_RUN and corresponding help, scaffold and design statements. Keep next, order, role/model guidance, judgments, takeover, review rejection and direct-command collaboration. Module hook/command run fields and scenarios/run have different purposes and remain. During implementation, revise the superseded Driving is a program and related launcher passages in design/posting.md, and sync generated adapters from their sources.

Only compose the Git operations order, enter and completion need; small shared functions are sufficient. Do not build a configurable workspace framework, migrate game branching, or add a scheduler, execution leases, automatic interruption recovery or concurrent release handling. Upgrade retains its existing flow and runs after development landings finish.

REQ-27 supplies the branch foundation. REQ-28 owns acceptance speed, fixtures, timing and exact-commit result reuse; it can reuse directly applicable Git functions without requiring a cross-practice workspace abstraction here. The agreed implementation order remains REQ-5 followed by REQ-28.

Keep the current acceptance-change practice: explain a discovered change to an existing scenario, obtain the human's authorization, then edit and land it. Add no migration process or archive directory. Only the proposals below have been prepared; existing approved scripts have not been changed.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
Four core scenarios and two existing-script adjustment proposals cover the simplified design. None is approved; Approved headers are empty. Execute them only through scenarios/run.

- `scenarios/todo/order-workspace.py`: order prepares and returns the sibling worktree without disturbing the caller; it reuses existing locations and takeovers, refuses preparation failures before claiming, and supports concurrent orders and postings from different workspaces.
- `scenarios/todo/enter-workspace-recovery.py`: enter creates or updates the same sibling workspace without claiming, preserving rebase commits, conflict continuation, abort and dirty-file protection without switching the caller.
- `scenarios/todo/completion-is-serial.py`: two completions queue before acceptance; after the first lands, the second updates before checking. Other orders can still post and claim; failed acceptance or changed source cannot finish, and fresh acceptance lands each item once.
- `scenarios/todo/run-is-retired.py`: run is absent and launch settings execute nothing; direct implementation and review orders still support rejection, fixes, resubmission, completion and human judgments, while scenarios/run remains.
- `scenarios/todo/module-answers-by-code.py`: the existing script's candidate changes only the final run call to next and a direct order, preserving its computed conditions and module assertions.
- `scenarios/todo/practice-swapped.py`: the existing script's candidate changes only the final run call to next and a direct order, preserving its practice, role, judgment and neutrality assertions.

The three existing enter scenarios' caller-directory assertions and the two run scenarios' automatic-dispatch promises need adjustment according to this requirement's decisions; the core scenarios preserve their still-applicable guards. Other fixture-only cwd adjustments retain existing assertions. Follow the current discussion-and-authorization practice for any change in acceptance meaning, without a new migration process or archive. No approved script has been modified.

Parallel acceptance, a separate publication protocol, automatic landing recovery, concurrent release and cross-practice workspace refactoring are outside REQ-5. Their unapproved proposals have been removed. req5_support supplies only fixture commands and bounded child-process barriers for the existing runner, not product infrastructure.

### Expected impact on existing scenarios

This inventory comes from a read-only review. No existing scenario has been edited, removed or replaced.

- Replace run-until-human.py and run-survives-rejection.py when removing the dispatcher. run-is-retired.py keeps direct implementation/review, rejection/resubmission and human-judgment visibility; autonomous dispatch is deliberately removed.
- Replace enter-creates-branch.py, enter-rebases-onto-main.py and enter-conflict-loop.py with the order-workspace.py and enter-workspace-recovery.py proposals. Change the old caller-checkout/draft-transfer/elsewhere-refusal expectations; retain branch identity, base revision, no claim on enter, rebase history, conflict continuation, abort and dirty-work preservation.
- Adjust only the final run-dependent portion of module-answers-by-code.py and practice-swapped.py, using their existing todo candidates. Retain the other assertions.

Eight further scripts are expected to need fixture-location adjustments, without changing their acceptance meaning:

| Existing script | Expected adjustment and preserved guard |
|---|---|
| requirement-to-done.py | Continue in the returned workspace, use an explicit alternate checkout when testing shared ownership, and read the snapshot from the main checkout; preserve approval gates and full-acceptance conditions. |
| work-record-on-branch.py | Inspect/write the work record in its workspace and inspect main separately; retain ledger/work-record separation and visibility guards. |
| done-one-commit.py | Create source commits in the item's workspace, and perform main checks and the forged-pointer probe in the main checkout; retain squash, pointers, sessions and blame assertions. |
| done-merges-own-branch.py | Use each item's workspace explicitly instead of switching one directory back and forth; retain wrong-workspace refusal, own-branch landing and conflict refusal. |
| defect-fixed-lands-one-commit.py | Make and finish the fix in its returned workspace; retain its one-commit landing, branch cleanup and ledger link. |
| defect-fixed-guarded.py | Run the configured failing/passing verification and fixed transition in the fix workspace; retain guard approval, cause and program-produced evidence checks. |
| dropped-branch-archived.py | Create work in the item workspace and leave its branch safely before checking archival; retain archived-ref content and history. |
| acceptance-refusal-keeps-failure-details.py | Place the failure-output fixture and complete in the item workspace; retain every output diagnostic and unfinished-state assertion. |

Thus seven scripts have a direct interaction change and eight have expected fixture-location changes. This does not add fifteen criteria. Pure ledger/provenance assertions are not changed merely because they take an order. Existing game start/finish scenarios, including order-then-start.py, stay with their current branching module; migrating that pipeline is outside REQ-5. Implementation may reveal additional setup-only adjustments, but the existing assertions remain the acceptance baseline.

