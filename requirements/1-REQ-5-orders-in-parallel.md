---
id: REQ-5
title: Several orders running at once
status: wanted
priority: high
about: [driver, order]
owner: developer
design_by:
scenarios_by:
from: []
created: 2026-11-12
updated: 2026-11-15
depends_on: [REQ-27]
---

# REQ-5 Several orders running at once

<!-- One requirement = the full record of one thing from wanted to done.
     wanted → design (in design) ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-11

Currently `./loom run` dispatches one order at a time, waiting for it to finish before the next. In the design several implementations run in parallel, each in its own worktree. `cmd_run` re-reads the ledger every round, there's no global lock, and claiming is the only lock, so going parallel doesn't touch the structure.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-15 但是现在你搞不清需求28和需求5的关系，后面有没有可能真的需要需求5的worktree以及有可能有重复建设呢 (quantuzo)
- 2026-11-15 好的，帮我开一个独立的subagent，尽可能的给他同步需求背景，让它一起一次性做完需求28和需求5的设计 (quantuzo)
- 2026-11-15 关于第一点，我想了下可能不需要考虑这么多，因为开始需求开发，在worktree里进行落地，已经是一个通用的开发时间，之前在没有任何约束仓库中进行需求开发时，codex claude等各类coding cli都能完成创建worktree，并在worktree中开发的动作，也许我们并不需要实现，底层coding harness都已经有这个机制了，你可以深度调查一下 (quantuzo)
- 2026-11-15 loom run不是没有完整的并行开发流程，我是觉得这个是一个开发编排，有点像是在用langgraph等框架，做一个claude code等通用coding cli的工作，有点多余了，当前所有的开发流程都是在现有的claude codex等cli中执行，而且也定义了需求设计场景设计的顶层开发流程，执行的很好，整个loom run都可以直接去了，免得之后持续往里面叠加内容，使得整个项目引入不必要的复杂度 (quantuzo)
- 2026-11-15 你这个合入锁，是在哪里检查呢？我们是有一个专门合并的命令还是流程吗 (quantuzo)
- 2026-11-15 好的，那只剩worktree切换那个问题了，剩下两个我都同意，再给我解释一遍 (quantuzo)
- 2026-11-15 但是第一步，harness凭什么会创建worktreeA，正确的交互路径不是我跟harness ai说开发需求，他调用loom order，loom完成worktree初始化，loom返回信息说开发在某个worktree进行，然后harness ai执行内置的worktree切换和会话切换吗 (quantuzo)

## Open questions <!-- @questions -->
- [x] Q-1 How does a requirement get its own worktree: an option on REQ-27's ./loom enter, or worktrees designed into enter from the start? → an option on enter: ./loom enter <ID> --worktree, added on top of REQ-27; REQ-27 stays one workspace (quantuzo)

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### One repository, one ledger, one workspace for each running deliverable

This completes the parallel production described in `design/posting.md` ("Order: one role, one ID, one claim", "Driving is a program", "Shape") on top of REQ-27. Orders belonging to different deliverables may execute together. Each deliverable still has one branch and one working directory; its executors succeed one another there. Worktrees share the project's ledger, branches and tags intentionally. Taking an order remains the business claim on work; concurrency introduces no second queue or ownership database.

Why: parallelism must preserve the same facts and judgments as serial work. Separate directories protect unfinished files; the shared ledger makes ownership and posted progress visible immediately.

### A workspace is a repository capability, shared with acceptance

Repository operations have one neutral workspace capability: locate a branch's existing worktree, create or reuse a requested worktree at a revision, return its absolute path, and remove an explicitly disposable, unused worktree safely. Its inputs are repository, revision/branch and destination; it does not require a deliverable, order, model or acceptance scenario. Git's worktree registration is the authority. Repeating a request reuses the matching workspace; a path occupied by something else or a branch already used elsewhere is reported rather than overwritten.

REQ-5 owns this common capability. The existing game-practice branching implementation delegates its corresponding Git operations to it, retaining its own branch planning and preparation policies. The requirement entry path uses the same capability, retaining REQ-27's branch naming, rebase and conflict rules. REQ-28 uses it directly for participants sharing a test repository, without manufacturing requirements or obtaining development orders. The capability does not decide which scenarios share a ledger, prepare sample projects, dispatch work, or delete a developer's unfinished files.

Why: the reusable unit is a repository workspace, not either kind of job. Sharing that unit avoids three implementations of worktree discovery and creation without making an acceptance runner behave like a production driver.

### Entering selects a workspace without disturbing its caller

The previously decided `./loom enter <ID> --worktree` creates or reuses the deliverable's workspace beneath the main repository's `.worktrees/<ID>/` and reports its path. The path is computed from repository and ID, not another ledger field. If the deliverable already lives elsewhere, its existing location is reported and reused by explicit worktree entry rather than creating a second home. Entry without this option keeps REQ-27's single-workspace behavior and its refusal to enter a branch checked out elsewhere.

Worktree entry brings that workspace's branch up to date under REQ-27's rules. Dirty existing work or an interrupted rebase is preserved and addressed in that workspace. Workspace preparation runs there, using that worktree's lock and the existing `workspace:ready` extension channel; preparation failure names the workspace and permits retry without claiming the deliverable. No parent checkout is switched to prepare another order. An executor taking over sees the same branch and unfinished work, subject to the existing takeover conditions.

Why: switching the driver's own checkout while its children run would mix code and work records. A workspace is where the order runs, not a hint the executor must remember to act on.

### Every dispatched order has an execution location

Order preparation and issuance use one path for direct commands and the driver. Explicit worktree orders and parallel dispatch select and prepare the target workspace before issuing a claim. Issuance rechecks eligibility and ownership in the ledger transaction; a lost race launches nothing. The resulting order identifies its execution directory, and the launch command runs with that directory as cwd and with the order's token. Role boundaries, work-record paths, module context and the project's locked engine are resolved for that workspace. An entry or preparation refusal issues no order and claims nothing. Interactive orders keep the existing caller-workspace behavior unless worktree execution is requested.

The practice supplies its deliverable-to-workspace policy: kinds owning a merge branch use the engine's requirement entry policy; the game practice supplies its thread/task policy through the same preparation boundary. A practice with no declared isolated workspace remains serial within its root. The driver neither learns practice-specific kind names nor guesses that an arbitrary root can safely run several writing orders at once.

Why: concurrency is safe only when the launch location is part of what Loom supplies. The driver must use the same entry conditions as a person taking an order.

### The driver fills available capacity from current facts

`./loom run` admits a bounded number of child executions, with a positive `--jobs` override, then project `[run] jobs`, then the machine's available CPU count; `--jobs 1` is the serial mode. It repeatedly reads the ledger and `next`, fills free slots in the existing priority order, and reconsiders newly eligible work when a child finishes or the ledger changes. At most one executor may use a deliverable's workspace at a time across all drivers, even if its role or status changes before that process exits. Two drivers may coexist: only the successful claimant launches an order, while the other reports it as being done elsewhere. Each driver's bound governs its own children; it is not a new machine-wide scheduler.

The existing human gates, dependency checks, interactive-role handling and bounded retry policy remain. Progress is determined from the dispatched deliverable's own posted changes, not unrelated ledger traffic. Rejection can dispatch the same deliverable again after its previous executor exits. A failed launch, refusal or branch conflict is reported for that order while unrelated eligible orders continue. Output identifies the order and workspace so concurrent output is attributable. The driver waits for its children before declaring that only human work remains and returns failure when dispatch/execution failures remain unresolved.

On interruption it stops admitting work and terminates and reaps the children it launched. It preserves their claims, branches, work records and uncommitted files; normal continuation/takeover rules apply. A driver restart reconstructs dispatchable work from the ledger, not a saved process queue.

A managed execution holds an exclusive workspace execution lease for the lifetime of its launched process group, in addition to its existing ledger order identity. This lease protects files, not business ownership: it is tied to live processes and has no persistent queue or second claimed-by field. Closing an order by posting a new status invalidates its token but does not release its workspace while its old executor can still write files. Any driver preparing a successor or an explicit worktree order must respect that lease; a still-active predecessor is reported and the driver continues with other work instead of launching another role in the same directory. It re-reads status and ownership and issues the successor only after the old execution is gone.

Normal exit, launch failure and interruption terminate and reap the managed child group before handing the workspace on. The lease remains effective if a dispatcher dies while its executor is still alive; abnormal termination releases it when the owning execution dies. After that, existing claims, order validity and stale/takeover rules determine whether work resumes; a stopped process is not permission to steal a still-valid claim. A crashed dispatcher leaves no permanently locked workspace file requiring manual deletion. Ordinary posting from an invalidated token remains refused independently of the execution lease.

Why: concurrency changes how many orders are in flight, not where progress lives or who decides whether stuck work should continue. A status transition can precede process exit; a cross-driver execution lease preserves REQ-27's one-executor-per-workspace boundary during that interval.

### Long execution does not occupy the ledger transaction

Ledger writes remain short serialized postings. Model execution, workspace preparation, verification and waiting for children happen outside the ledger write lock; before posting their result the command rechecks its token, status, gates and the version of work the result describes. A short repository workspace operation coordinates competing creation/reuse requests. These are resource critical sections, not a new business claim and not a lock held for the lifetime of all work.

Why: a correct parallel driver would still stall if one requirement's acceptance held the shared ledger lock for several minutes. Rechecking facts at posting time retains the ledger's authority without serializing all computation.

### Concurrent completion and release publish only the work they checked

`done` still runs from the deliverable's own workspace and lands one squash commit carrying the ledger/work-record pointers. For concurrent completion, the branch must first contain the current target branch; otherwise entry/rebase is required before verification. Verification runs outside publication and ledger locks, against a fixed description of that workspace's inputs. Before publishing, Loom rechecks those inputs, the target tip and the posting conditions. Changes to source or another order's advance of the target refuse publication and direct the executor to enter and verify again; a clean textual merge alone is insufficient evidence about the combined code. The program may append its own verification evidence to the work record as today; that output never certifies a different input version for subsequent reuse (REQ-28).

A brief per-repository publication critical section coordinates target updates, ledger completion/pointers and version-tag creation. It never waits for verification and never begins while holding the ledger write lock; when both locks are needed, publication precedes the short ledger transaction. A competing completion cannot overwrite another commit or publish a premature completed status. If publication is interrupted between durable Git and ledger steps, retry reconciles the existing commit by deliverable and its pointers, recording the same landing rather than making another squash commit. Failed preconditions retain the branch and its work for recovery. A checked-out target must be clean and may only be updated through this coordinated path.

A release identifies an exact commit and verification inputs before checking them, then rechecks the target and version choice before creating its annotated tag under the same publication coordination. If they changed it refuses with a retry explanation. Existing rollback semantics remain. Other orders may keep editing and posting while a completion or release verifies. REQ-28 may later supply reusable verification evidence, but REQ-5's correctness does not depend on its performance optimization.

Why: sharing main and tags is part of real worktree collaboration. Parallel execution must not turn a check of one version into approval to publish another, or make success depend on which process won a filesystem race.

### Scope and relationship to REQ-28

`depends_on: [REQ-27]` records the already completed branch-per-deliverable foundation. REQ-28 depends on REQ-5's neutral workspace capability, so implementation order is REQ-5 followed by REQ-28; REQ-5 is accepted using the existing slower runner. REQ-5 owns production execution and safe shared-repository publication. REQ-28 owns fixture construction, test-world boundaries, scenario scheduling and verification evidence reuse. They do not introduce a shared all-purpose job scheduler, permanent test environments, scenario tiers, or parallel executors inside a single requirement.

The design is ready for human confirmation. After confirmation, acceptance scenarios must cover workspace reuse and untouched parent checkout, racing claimants, real overlap of different deliverables, dependency/human-gate blocking, rejection and failure without stalling peers, interruption/takeover, and competing completion/release with no lost work, premature completion or duplicate landing. These are the next scenario-writing obligations, not approval of scenarios that have not been written.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->

