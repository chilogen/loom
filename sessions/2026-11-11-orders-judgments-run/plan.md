# Thoughts

This plan is for the Agent taking over the implementation. You haven't seen the earlier conversation; everything you need is here and in the files it points to.

## What it should become

`ROADMAP.md` has three items to implement, all from `design/posting.md`. The standard for done: the seven scenarios in `scenarios/todo/` move to `scenarios/`, all ten scenarios pass in `scenarios/run`, and `ROADMAP.md` goes back to "none yet".

The three items depend on each other in order; do them in this order, with a separate commit for each when done:

1. Orders: `order-complete.sh`, `stale-order-rejected.sh`
2. The entry point for judgments: `by-hand.sh`, `said-in-chat.sh`, `judgment-binds-version.sh`, `judgment-self-sufficient.sh`
3. The driver: `run-until-human.sh`

## Before starting

- Read all of `design/posting.md` and the seven scenarios, `scenarios/lib`, `scenarios/run`. No need to read other designs.
- Branch off `main` to do it. This directory is this piece of work's session: when done, fill in `change.md` and `result.md` and commit them with the code. On commit, jitr checks whether the branch has a session; `git add` first and then run `git commit` separately — writing them in one command gets blocked.
- Commit messages in Chinese, following the style already in `git log`.

## Principles for weighing trade-offs

"Trust first" in the design is the standard for all trade-offs this time (quantuzo, 2026-11-11): the process is there to help Agents do better, not to stop them doing wrong.

- Doing: delivering the full context, preventing accidental missteps (two sessions writing the same task, the approved spec differing from the one in production).
- Not doing: making it impossible for someone deliberately going around. Tokens don't need to be secret or tamper-proof, the page needs no authentication, and writable scopes are declared only, not enforced.
- `./loom` writes without a token are let through as before. That's how a human's conversation works when it hasn't taken an order, and three existing scenarios depend on it.

## Current state (verified)

- The engine is in `loom.py` (command-line parsing and dispatch, `cmd_<name>`) and `loomkit/`. A single Python file stays under 500 lines (jitr rule); `deliverables.py` already has 405, so new features go in new files.
- Claims: `_claim` in `loomkit/deliverables.py`. Only `claimable` kinds (tasks) can be claimed; claiming sets the status to `doing` and writes `owner`. Taking over requires no activity for longer than `stale_after_hours` (`stale_after` in `loomkit/pipeline.py`, reading core config).
- Gates: `[[gates]]` in `core/module.toml`; `Registry.gate_fields` and `Pipeline.entry_problems` check that gate fields are non-empty. `LOOM_GATE_BY=<human>` only affects the ledger commit's description and the `Loom-Gate-By` trailer (`identity_trailers` in `loomkit/base.py`), not the checks.
- To-dos: `next_groups` and `derived_next` in `loomkit/pipeline.py` produce "a title + some lines of text", and which role it goes to is only written in the title text (`→ loom-implementer`), with no structured field.
- Timeline: `cmd_history` in `loomkit/session.py` reads only git commits.
- Roles: `roles(reg)` in `loomkit/harness.py` reads each module's `agents/*.md`. The Claude adapter writes the role files verbatim into `.claude/agents/`.
- `$EXAMPLE` in scenarios is a copy of `core/examples`: no git, no `loom.toml`, ledger not enabled, deliverables directly under `pipeline/`. Currently `./loom history THREAD-0002` in it outputs "(no records)".

## Two known pitfalls, handle first

### Pitfall one: `run-until-human.sh` doesn't run under the current rules

The fake harness's implementer in the scenario only does `add evidence` and `set status=review`. Now `TASK-0004 → review` is refused by three entry conditions: missing "Approach and trade-offs", missing "Verification evidence", missing the fix record for `BUILD-0001#FB-2`.

- "Verification evidence": add an `evidence` entry to tasks (written into `@evidence`); the scenarios already require this command to exist.
- The other two are rules set by humans: **entry conditions must not be loosened to suit the scenarios**. The scenarios need changing: the fake harness's implementer branch adds two steps, writing "Approach and trade-offs" and `add … fix fb=BUILD-0001#FB-2 …`. "Approach and trade-offs" can currently only be written into the file by hand; suggest likewise adding an entry (such as `approach`) so it can be written by command.
- Scenarios are approved by humans; before changing one, explain the change to quantuzo and get agreement (jitr rule `loom-dev.scenario-human`). If the human already agreed at handoff, change it directly and note it in `change.md`.

### Pitfall two: `$EXAMPLE` has no ledger, so "by hand" and "by proxy" have nowhere to be recorded

`by-hand.sh` and `said-in-chat.sh` need to read provenance from `./loom history`, and the timeline comes from the ledger's git commits.

Decision: provenance is recorded in ledger commits (a new trailer, e.g. `Loom-Source: by-hand`), and `history` prints it on that line. To that end `scenarios/run` builds `$EXAMPLE` as a git project with a ledger (`git init`, writing a `loom.toml` that enables `[ledger]` with `push = false`, initializing the ledger, putting `pipeline/` into the ledger). None of the three existing passing scenarios use `$EXAMPLE`, so changing `run` doesn't affect them.

`run` and `lib` aren't scenarios themselves; they can be changed, but state what changed in `change.md`. If setting up a ledger doesn't work out, the fallback is writing provenance into the deliverable's own record lines and having `history` read them; if you choose the fallback, explain why in `result.md`.

## Item one: orders

**Behavior**

- `./loom order <ID> --as <role> [--takeover]` outputs a JSON with at least these keys:
  - `id`, `as`: which deliverable, which role.
  - `role`: the full role description.
  - `context`: what to read before starting. Tasks use the existing `task_context` (which already inlines the thread's acceptance criteria); other kinds use the content of `show`.
  - `writable`: where it may write. For a task, its worktree path (containing the task ID); declared only, not enforced.
  - `model`: model tier.
  - `token`: the identity for posting.
- Taking an order is claiming. Claimable kinds follow the existing `_claim` rules (refuse if dependencies are unfinished, or if already claimed and not timed out), with `owner` written as the value of `--as`, so the role name shows in that line of `./loom next production`.
- When a command writes the ledger with `LOOM_ORDER=<token>`: the token must be this order's currently valid one, otherwise it's refused with "the order has been taken over"; when valid, the default `by` of record lines and the commit's Agent identity come from the order's role, no need to pass them.
- `--takeover` issues a new token, and the old token lapses with it.
- Env var `LOOM_STALE_AFTER_HOURS` overrides the timeout in config.

**Practice**

- An order's claim is recorded in the ledger, one file per order (e.g. `orders/<ID>.<role>.json` at the ledger root, holding the token and issue time). With one file each, different orders don't conflict across machines, and concurrent claims of the same order are ordered by the ledger push being rejected. Don't make it a single master file.
- A random string is enough for a token. A review order (task in `review`, `--as reviewer`) doesn't change the task's `owner`; there's only the order file.
- Model tier: projects configure it per role in `loom.toml`, with defaults declared by modules in the role file's front matter. After adding the new key, confirm the generated `.claude/agents/` is unaffected, stripping it in `roles()` parsing if needed.
- The existing `./loom claim` and the branching module's `./loom start --as` stay usable; `one-task-one-commit.sh` depends on them.
- Tokens are only checked for "still valid", without limiting which deliverables they can write.

## Item two: the entry point for judgments

**Behavior**

- `./loom next human --json` outputs `{"judgments": [...]}`, each card having:
  - `what`: what is being judged, including the deliverable ID.
  - `basis`: the original text of the basis. For the finalization card, it's the spec (including acceptance criteria).
  - `options`: each option has a name, what choosing it writes, and `then` (what happens after choosing).
- `./loom open` starts a local page: the cards waiting on a human are at the top, and clicking an option posts it. Parameters the scenarios use: `--no-browser`, `--port 0` (random port), `--print-port` (print the port and return, leaving the server in the background), `--stop`.
- The page accepts `POST /judge` with request body `{"id": ..., "set": {...}}`. The server fills in the gate fields itself (the human's name taken from the git user), with provenance recorded as "by hand".
- An Agent running `./loom set` with `LOOM_GATE_BY=<human>` can still pass gates, with provenance recorded as "by proxy".
- An approval only holds for the version seen at the time: passing a gate records a digest of the basis content; if the basis changes later, the deliverable reappears in `./loom next human` (the card says the spec changed after approval), and it and its tasks no longer appear in `./loom next production`. The status doesn't roll back automatically; "expired" is computed, not written down. It recovers once approved again.

**Practice**

- The engine doesn't know words like "thread" or "finalize". A card's basis and options are declared by modules in `[[gates]]` (e.g. `basis = ["@spec"]`, an `options` list), and the engine only renders and executes them.
- The digest is stored in the deliverable's front matter, independent of git. Old deliverables without a digest don't count as expired.
- The page server holds no state: it re-reads the ledger on every request, so killing it loses no facts. The file recording the process ID lives in the system temp directory or under `.git`, not in the ledger. Standard library only.
- The page itself just needs to be usable: list cards, basis, option buttons. No authentication, nothing beyond the board.
- If `./loom check` re-checks gate fields, make sure it agrees with the "expired" computation.

## Item three: the driver

**Behavior**

- `./loom run`: uses `./loom next` to find what Agents can do, issues orders one by one, writes the order JSON to a temp file, runs the launch command (`{order}` replaced by the file path), recomputes after it finishes, until nothing is dispatchable.
- The launch command comes from project config, overridden by env var `LOOM_RUN`.
- Explain why when stopping. When only human work is left, the output must contain "only things waiting on a human remain" and list them. Running again does nothing and outputs the same sentence.
- If an order finishes without any change to the ledger, it isn't dispatched again this round and is listed under waiting on a human. Otherwise an executor that does nothing would cause an infinite loop.

**Practice**

- To-dos should carry a structured "which role it goes to". Add a role field to `[[inbox]]`, and make the roles hard-coded in titles in `derived_next` structured output as well; title text is kept for humans.
- Not every to-do can be dispatched: design work needs live interaction with a human and isn't dispatched. Whether it can be dispatched is decided by declaration, not guessed by the engine.
- The driver has no state of its own; how far things have got is all in the ledger's claims. It calls no model and doesn't read session content.
- This item doesn't require parallel dispatch; sequential execution is fine; but don't write structures that would block parallelism later (such as a global lock).

## Wrapping up

- Seven scenarios moved from `scenarios/todo/` to `scenarios/`, and `scenarios/run` passes in full.
- Remove these three items from `ROADMAP.md`.
- New usage Agents need to know is written into the sources that get generated out: the entry guide in `core/skills/loom/` (orders, `./loom run`, `./loom open`, by proxy and by hand), the relevant role files, the command notes at the top of `loom.py`; `core/docs/` synced. Agents in game repositories can't read `.loom/`, so writing it elsewhere is as good as not writing it.
- Fix the directory and descriptions in `README.md` too if they're off.

## Not doing

- "A ladder", "Loom doesn't touch models" and "Two kinds of record" have no scenarios and aren't implemented this time; "The ledger records provenance" does only the two kinds "by hand" and "by proxy".
- The dsh connection and the MCP connection.
- Warp (`design/weave.md`).
- Migration scripts: not applicable before the first game is onboarded (rule `loom-dev.from-scratch`).

## What to state clearly when handing back

The human will have another Agent review this implementation. Write in `result.md`:

- The full output of `scenarios/run`.
- Every change to scenarios, `scenarios/run` and `scenarios/lib` and its reason, and whether the human agreed.
- Where and why this plan was deviated from.
- What's unfinished, uncertain, or needs a human decision.
