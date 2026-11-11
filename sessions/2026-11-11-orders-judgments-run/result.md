---
status: done
date: 2026-11-11
---
# Results

All three are done, on branch `orders-judgments-run` (quantuzo asked on 2026-11-11 to squash the three into one commit for easier review; the plan originally asked for a commit per item). Not pushed, not merged into `main`.

## Verification

The full output of `scenarios/run` (twelve scenarios, all pass):

```
PASS adapters-know-nothing
PASS by-hand
PASS fresh-game
PASS judgment-binds-version
PASS judgment-self-sufficient
PASS one-task-one-commit
PASS order-complete
PASS order-then-start
PASS run-survives-rejection
PASS run-until-human
PASS said-in-chat
PASS stale-order-rejected
```

Walked through by hand beyond the scenarios, not written as scenarios:

- Page: `GET /` renders judgment cards and the board; `POST /judge` with an illegal status returns 400 and the reason; repeating `./loom open --stop` doesn't error.
- Re-approving on the page after an approval expired: the finalization card disappears, and the thread returns to `./loom next production`; `./loom check` warns while it's expired.
- `./loom run`: without a configured launch command, explains how to configure one and exits with 1; when the executor does nothing it doesn't loop forever, and that order is listed under "dispatched but not done"; running again after the timeout takes over and redispatches.
- In a newly created game repository, `./loom check` and `./loom sync --check` are clean, and `.claude/agents/` has neither the `model` nor the `interactive` key.
- `POST /judge` with `Content-Type: text/plain` returns 415, and the thread isn't approved; an illegal status still returns 400 with the reason; `GET /` works normally.
- With only `[roles.loom-reviewer] model` in `loom.toml`, the order's `model` picked it up.
- An implementer holding an order can write; a session without an order is refused with `./loom claim --as implementer`; after the timeout, `--as xiaohong --takeover` takes over successfully, and afterwards writes with the old token report "the order has been taken over".
- The assertions of the same name in `run-survives-rejection.sh` and `order-then-start.sh` both fail when the corresponding implementation is removed.

Not verified: real harness launch commands (only run with the fake harness and `true`); a remote with several machines taking the same order at once; actually clicking buttons in a browser (requests only sent with `curl` and `urllib` in scenarios); the branch where the page replies 500 (no input found that reliably triggers an unexpected exception; only the code was read).

## Changes to scenarios, `scenarios/run`, `scenarios/lib`

| File | Change | Reason | Did the human agree |
|---|---|---|---|
| `scenarios/run-until-human.sh` | the fake harness's implementer branch does two more steps, `add approach` and `add fix fb=BUILD-0001#FB-2 …`; assertions unchanged | `TASK-0004` is a fix task, and entering `review` needs the approach and fix records; entry conditions not loosened | agreed (quantuzo, at handoff on 2026-11-11) |
| `scenarios/order-then-start.sh` | new: an implementer who took an order can start; a session without an order is refused whether it gives another name or the same role name | taking an order is claiming, so the implementer must be able to start; the same name shouldn't bypass the claim | agreed (quantuzo, 2026-11-11) |
| `scenarios/run-survives-rejection.sh` | new: the reviewer sends it back once, and the driver still finishes the task | the existing scenario only went through a single pass, missing the stall after a send-back | agreed (quantuzo, 2026-11-11) |
| The other six scenarios | only moved from `scenarios/todo/` to `scenarios/`, content unchanged | implementation done | not needed |
| `scenarios/run` | `$EXAMPLE` is built as a git project with a ledger, branching enabled | provenance is recorded in ledger commits; where tasks may write is declared by branching | allowed by the plan, not asked item by item |
| `scenarios/run` | scenarios run with `bash` instead of `sh` | dash's `echo` expands `\n` inside JSON strings, so the approved scenarios' style can't be parsed under dash | **not asked, and not mentioned in the plan either** |
| `scenarios/lib` | unchanged | | |

## Deviations from the plan

- **Scenarios now run with bash.** See the table above. The other way was to keep newline escapes out of order JSON, which would distort the output format.
- **`$EXAMPLE` enables the branching module.** The plan only said to set up a ledger. A task's "worktree path" is a branching concept the engine and core don't know, so branching declares it with the new `[[writable]]`; in a project with only core enabled, a task order's `writable` is an empty list.
- **`./loom next human --json` gained a key `others`.** The plan only required `judgments`. Getting off the ground, playtests and open questions are things waiting on a human that can't be settled with a click, so they go in `others`; otherwise the JSON wouldn't be complete.
- **How an order counts as "still running".** The plan didn't specify. The approach: once the deliverable's status changes, all orders on it end (the order file records `closed`) and can be issued again right away; if it hasn't changed, the order is running. A token lapses only when replaced by a new token, or when someone takes over the claim by name; after the deliverable's status changes, the old token can still write.
- **An order's `context`** for a task is the full task document plus `task_context`, not just `task_context`; otherwise the executor wouldn't get the task description.
- **The default `by`** applies not only to orders: `LOOM_AGENT` in the environment is used too.
- **The same order is dispatched at most 3 times per round** (`MAX_ROUNDS` in `loomkit/run.py`). Not in the plan; it's so repeated review send-backs don't loop forever.
- **`cmd_next` moved to `loomkit/judgments.py`.**
- **`./loom open` only opens Loom's page**; it doesn't open the harness's conversation window per project config. The design's "Shape" section mentions the latter; the plan and scenarios only require the former.

## Left undone

What's left undone or undecided doesn't stay here; each is a file in `requirements/`:

- In the design but not done this time because there are no scenarios: `must-by-hand`, `open-beside-conversation`, `orders-in-parallel`, `ladder`, `where-evidence-came-from`, `session-locator`, `mcp`, `dsh`.
- Raised during review and trial use: `order-claims-by-role`, `readable-page`, `engine-readable-in-parts`.

## What the human decided (quantuzo, after the 2026-11-11 review)

- Scenarios now run with bash: agreed.
- Model tiers `strong` / `balanced` / `fast`, with design, planning and review defaulting to `strong` and the rest `balanced`: agreed.
- Every write with `LOOM_GATE_BY` records "by proxy", not just passing gates: agreed. The Agent claims to be relaying the human's words, so recording "by proxy" is accurate.
- In projects without the ledger enabled, order files land in `orders/` at the project root: core's managed `.gitignore` block adds `/orders/`, keeping them out of the code repository.

## Still holds, no decision needed

- The page's default port is 7420; the process ID file is named by a hash of the project root path and placed in the system temp directory.
- If a module tool writes the ledger by calling the engine directly instead of through `./loom`, order tokens aren't checked. branching's `start` / `finish` change status through `./loom`, so they're unaffected.
- Apart from scenarios there are no unit tests, and this repository never had any.
