# Changes

Write as behavior: how it was, how it is now.

## Item one: orders

- "Handing to a role" used to be only `./loom claim --as <name>`, with the executor fetching the role description and context itself. Now `./loom order <ID> --as <role> [--takeover]` outputs a JSON: role description, context (a task inlines its thread's acceptance criteria), where it may write, model tier, and the token for posting. stdout is only JSON; hints from claiming and hooks go to stderr.
- Taking an order is claiming: when the task is in `todo` / `doing` it follows the existing claim rules, with `owner` written as the role name, visible in that line of `./loom next production`. Non-claimable deliverables (tasks under review, threads) only get the order file.
- Each order has a file `orders/<ID>.<role>.json` at the ledger root, holding the current token and issue time. If the deliverable's status hasn't changed since issue, the order counts as "still running", and taking it again needs `--takeover` plus going quiet past the timeout; once the status changes, all orders on this deliverable end (the file records `closed`) and can be issued again right away.
- Writes with `LOOM_ORDER=<token>` check the token inside the ledger transaction: if it isn't the current one, refuse with "the order has been taken over". When valid, the commit's `Loom-Agent` and the default `by` of record lines come from the order's role. Writes without a token work as before.
- Env var `LOOM_STALE_AFTER_HOURS` overrides the timeout in config.
- Model tier: `model` in the role file's frontmatter (default `balanced`), overridden by the project with `[roles.<role>] model` in `loom.toml`. The `model` and `interactive` keys are only for `./loom` and are stripped when generating `.claude/agents/`, so the generated files are the same as before.
- Where it may write: modules declare it with `[[writable]]`; branching declares the worktree for tasks. Declared only, not enforced.
- Tasks gain two entries, `approach` (approach and trade-offs) and `evidence` (verification evidence); these two sections used to be written into the file by hand only.
- `./loom claim` and `./loom start --as` are unchanged.

## Item two: the entry point for judgments

- What waited on a human used to be only a one-line title plus ID in `./loom next human`, and the human had to dig through files for the basis. Now `./loom next human --json` outputs `{"judgments": [...], "others": [...]}`: each judgment card has what is being judged (`what`), the original text of the basis (`basis`), and what each option writes and what happens after choosing it (`options[].set` / `writes` / `then`); `others` are the rest waiting on a human (getting off the ground, playtests, open questions).
- A card's basis and options are declared by modules in `[[gates]]` with `basis` and `options`; the engine only renders and executes them. Both of core's gates, finalization and triage, declare them.
- Every human judgment used to go through an Agent's hands or the human typing commands. Now `./loom open` starts a local page: judgment cards at the top, clicking an option posts it, and the board below. The page accepts `POST /judge` and fills in the gate fields itself (the human's name taken from the git user). The server holds no state; its process ID is recorded in the system temp directory.
- Ledger commits gain a `Loom-Source` trailer: done on the page records "by hand", with `LOOM_GATE_BY` records "by proxy". `./loom history` prints [by hand] or [by proxy] after that line.
- Approvals bind to a version: passing a gate records a digest of the basis in front matter `basis_digest`. If the basis changes later, the deliverable reappears in `./loom next human` (the title says the basis changed after approval), and it and the deliverables with it in their basis no longer appear in other to-dos; the status doesn't roll back, and it recovers once approved again. Deliverables without a digest don't count as expired. `./loom check` warns about expired approvals, using the same function.
- `cmd_next` moved from `deliverables.py` to the new file `judgments.py`.

## Item three: the driver

- "Production" used to rely on the Agent in the entry guide looping in conversation and dispatching sub-Agents. Now `./loom run` is a program: it uses `./loom next` to find dispatchable to-dos, issues orders one by one, writes the order JSON to a temp file, runs the launch command (`{order}` replaced by the file path, with `LOOM_ORDER` and `LOOM_ORDER_FILE` also in the environment), recomputes when it finishes, until nothing is dispatchable.
- Launch command: env var `LOOM_RUN`, else `[roles.<role>] run` in `loom.toml`, else `[run] command`. With dispatchable orders but no launch command, it explains how to configure one and exits non-zero; with nothing dispatchable, no launch command is needed.
- To-dos carry a structured role: `[[inbox]]` gains a `role` field, and the roles in `derived_next` that used to be only in titles became fields too; title text unchanged.
- Whether it can be dispatched is declared by the role: roles whose file frontmatter says `interactive: true` (the design role) aren't dispatched, and are listed under "to do together with a human".
- When stopping, list: what's already being done or waited on, what waits on a human, what needs doing together with a human, what was dispatched but not done. When only human work is left, output "only things waiting on a human remain".
- If an order finishes without changing the ledger, it isn't dispatched again this round; an order dispatched 3 times in one round without converging isn't dispatched again either. Both are listed for a human. Orders already taken by another driver or session are skipped.
- The claim of an order that wasn't done is still there; after the timeout, the next `./loom run` takes over and redispatches.

## Changes to scenarios (quantuzo agreed at handoff on 2026-11-11: "同意改 run-until-human.sh 的假 harness")

- `run-until-human.sh`: the fake harness's implementer branch used to do only `add evidence` and `set status=review`; now it does two more steps: `add approach` and `add fix fb=BUILD-0001#FB-2 …`. Why: `TASK-0004` is a fix task, and entering `review` requires "Approach and trade-offs" and a fix record for each FB — a human-set entry condition, not to be loosened to suit the scenario. Not one assertion line changed.
- The other six scenarios only moved; their content didn't change.

## Changes to `scenarios/run` (not the scenarios themselves; the human didn't agree to them one by one, the plan allows and requires stating them)

- `$EXAMPLE` used to be a bare copy of `core/examples` (no git, no ledger). Now it's built into a project: git repository, `loom.toml` (branching and ledger enabled, no push), deliverables put into the ledger. Why: provenance is recorded in ledger commits, so without a ledger there's nowhere to record it; branching is enabled because "where a task may write" is declared by it.
- Scenarios used to run with `sh`, now with `bash`. Why: approved scenarios pass JSON with `echo "$order" | jget …`, and dash's `echo` expands `\n` in the string into newlines, so the JSON can't be parsed. Changing how they're run touches less than changing seven scenarios.

## Addendum: an implementer who took an order can start (quantuzo 2026-11-11: "你现修一下第一条")

- Taking an order used to write the task's `owner` as the role name, so when the implementer then ran `./loom start TASK-x --as <own-name>` per the role description, it was blocked by "already claimed by implementer" and couldn't create the branch and worktree. Now, when claiming while holding this task's order (`LOOM_ORDER`), the identity is the order's role, regardless of the name given in `--as`; sessions without an order are still blocked.
- The implementer role's description now says: with an order, use `LOOM_ORDER=<token> ./loom start TASK-x --worktree`; only without one use `--as <name>`.
- New scenario `scenarios/order-then-start.sh`, approved by quantuzo 2026-11-11. Fails before the fix, passes after.

## Addendum: fixes after review (quantuzo 2026-11-11: "并进这份 session 一起做，你的两个问题我都同意")

Another Agent reviewed this implementation and raised six points, all fixed.

- **The driver keeps dispatching after a review send-back.** Whether an order was "still running" used to be inferred from "the deliverable's status equals its status when issued"; after a task was sent back and reached `review` a second time, the first review's old order was taken as still running, and `./loom run` reported "less than 2 hours, can't take over" and stopped, while its output said "only things waiting on a human remain". Now an order ending is an event: when the status really changes in `Pipeline.transition`, all orders on that deliverable are marked `closed`. Tokens are unaffected (the reviewer still needs the token for `./loom finish` after setting `done`).
- **A session without an order reporting the same role name is also blocked from claiming.** Previously, once `owner` was written as a role name, another session's `./loom start TASK-x --as implementer` passed simply because the name matched. Now, when the task's claimant holds an order still running, any session not holding that order's token counts as someone else and goes through the existing refusal and timeout takeover rules. After a successful takeover by name, the predecessor's order file is deleted, so the old token can no longer post.
- **`./loom next human --json`'s `others` no longer drops items.** Deduplication used to rely on "the IDs of this to-do group all happen to have judgment cards"; when a thread with an expired approval was also the only deliverable with open questions, the whole "open questions" group vanished. Now to-dos have a structured field `gate` (which gate it came from), and `others` is exactly those not from a gate.
- **Both forms of `[roles.<role>]` in `loom.toml` work for both `model` and `run`.** `model` used to accept `reviewer` and `loom-reviewer`, `run` only the former. Both now go through `role_config`, short name first.
- **The page replies 500 with the reason on unexpected errors.** Previously only a command's refusal was caught; on other exceptions the connection just dropped and nothing happened on the page. The page script shows "the page server didn't respond" when the request can't be sent or the reply isn't JSON.
- **`POST /judge` accepts only `Content-Type: application/json`, otherwise replies 415.** It used to accept `text/plain` too, so any web page you browsed could pass a gate for you without a preflight and have it recorded as "by hand". This isn't about stopping Agents from going around; it's about not letting third-party pages impersonate the human.

Changes to scenarios (both agreed by quantuzo on 2026-11-11):

- New `scenarios/run-survives-rejection.sh`: the fake harness's reviewer sends back the first time and passes the second, asserting the task ends `done`. Fails before the fix, passes after.
- `scenarios/order-then-start.sh` gains one assertion: a session without an order is also refused with `--as implementer`. That line fails before the fix.

## Addendum: clearing what waits on a human out of the session (quantuzo 2026-11-11: "我完全认可你刚刚的归类和建议")

- `result.md` used to hold seven "needs a human decision" items while its status said "done"; nobody reads a session after it's committed, so these would be lost. Now each has a place: those the human answered are recorded in `result.md` "What the human decided", small problems were fixed directly, and the rest registered in `ROADMAP.md`.
- `ROADMAP.md` used to have only "To implement", saying "none yet", and items confirmed in design but without scenarios had nowhere to be recorded. Now it has two more sections: "Design confirmed, scenarios still missing" and "No design yet", neither of which can be started directly.
- In projects without the ledger enabled, order files used to show up in the code repository's workspace. Now core's managed `.gitignore` block has `/orders/` (written by `./loom sync`). Projects with the ledger enabled are unaffected; order files are still committed in the ledger.
