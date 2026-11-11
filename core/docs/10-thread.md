# 10 · Writing deliverables

Each deliverable = **one Markdown file** in the ledger: it starts with flat frontmatter (`key: value`, lists written `[A, B]`, no multi-line values), and the body is split into sections per the template. `./loom check` validates the rules on this page.

**Anchors are a contract.** Headings in templates are written as `## Spec <!-- @spec -->`, `### Acceptance criteria <!-- @spec.ac -->`: the heading text is for humans, `@spec.ac` is for programs. Anchors are never deleted or changed; sections that don't apply say "none". Programs (gates, hooks, UI) always take blocks by anchor, never by heading text.

**Entries are written by commands.** Content in a block, one per line, read back by programs — FR/AC/PQ, open questions Q-n, tuning log, log, progress, review, feedback FB-n — is appended with `./loom add <ID> <entry> k=v …`: numbering, dates and format are handled by the script; Agents only give content. `./loom add <ID>` lists the entries available for this deliverable and their formats. Formats are declared in `[[entries]]` in `module.toml`, the same one for writing and reading; `check` warns when a hand-written line doesn't match the format.

| Command | Purpose |
|---|---|
| `./loom add THREAD-0001 question title="Hit while dashing" by=implementer-1 from=TASK-0002 text="…"` | appends `- [ ] Q-n **Hit while dashing** (implementer-1, from TASK-0002): …` and sets TASK-0002 to blocked |
| `./loom resolve THREAD-0001#Q-1 "interrupts (director)"` | check it and write `→ answer`; TASK-0002 goes back to todo when it has no other open questions |
| `./loom report "bounced bullets pass through walls" --by implementer-1 --why "…"` | record a problem as feedback, attached to the latest build (creating one for main if there's no build yet) |
| `./loom new task "…" --from BUILD-0001#FB-2 BUILD-0001#FB-5 THREAD-0001` | bundle to-fix items into a task, appending `TASK-xxxx` after each FB's destination |
| `LOOM_GATE_BY=director ./loom resolve BUILD-0001#FB-3 "ignore: ……"` | triage: write the destination (a human's decision, stating who) |
| `./loom export [ID…]` / `./loom export --schema` | a deliverable's block tree JSON (anchors, tables, parsed entries, chains) / kinds and format notes. The UI reads only this and never parses Markdown itself |

`<ID>#<entry>` (such as `BUILD-0001#FB-2`) is also a deep link: for humans and the UI alike it points to the same line.

| Common field | Notes |
|---|---|
| `id` `title` `status` `created` `updated` | required; IDs increment with four digits, assigned by `./loom new`, never reused |
| `from` | list of upstream IDs, forming the chain |
| `owner` | the human or Agent currently responsible |

File names `pipeline/<dir>/<ID>-<short-name>.md`. Refer to other deliverables by ID directly (`THREAD-0003 AC-2`). Numbering inside a thread uses `FR-n` `AC-n` `PQ-n`; feedback inside a build uses `FB-n`.

## thread THREAD

Template: [templates/thread.md](../templates/thread.md).

| Section | Who writes it | When |
|---|---|---|
| `## Core experience` | **humans** (Agents don't invent it for them) | at the start |
| `## Hypotheses to validate` | humans, Agents may add | at the start; if no prototype is needed, write "no prototype needed" and the reason |
| `## Prototype` (how to run, tunable parameters, tuning log, findings) | the design Agent; the tuning log records the human's own words | `prototype` |
| `## Spec` (experience goals, scope, functional requirements, tunable parameters, acceptance criteria, playtest focus, asset needs, technical constraints, prototype content to carry over) | the design Agent | after the human says "this is it" |
| `## Open questions` | any Agent asks, humans answer | any time |
| `## Log` | gate decisions, spec changes, stage transitions | appended, never deleted |

| Fields / rules | |
|---|---|
| `approved_by` | required on entering `production` (finalization gate), must be a human |
| `decided_by` | required when `parked` / `dropped` |
| `branch` `merged` | written by `./loom start` / `./loom finish` |
| entering `review` / `production` | `## Spec` has real content; `## Open questions` is empty |
| after `production` | every AC is covered by at least one task's `covers` (warning) |

**Production's promise**: implement only what the spec states; values follow Spec · Tunable parameters; any deviation goes back to open questions.

## Task TASK

Template: [templates/task.md](../templates/task.md). **Every task has a basis**, of only two kinds: a finalized thread (`from` contains `THREAD-`), or triaged feedback (`--from BUILD-x#FB-n`, whose destination names this task). Tasks only from feedback are called **fix tasks**, and one can bundle several FBs; if you know which thread it belongs to, put it in `from` too, and `./loom show THREAD-x` lists this fix.

| Fields / rules | |
|---|---|
| `lane` | `game` `tool` `asset` `infra` |
| `covers` | the `AC-n` covered |
| `depends_on` | tasks depended on; can't be claimed while dependencies are unfinished |
| `owner` | required when `doing` (written on claim) |
| `blocked_reason` | required when `blocked`; the question itself is written in the thread's open questions |
| entering `review` / `done` | `## Approach and trade-offs` and `## Verification evidence` have real content; a fix task's `## Fixes` has one line per FB: repro, root cause, failing before the fix, passing after (`./loom add <TASK> fix fb=BUILD-x#FB-n …`) |
| Commits | commit as often as you like on a task branch; `./loom finish` squashes it into one commit `[TASK-x] <title>` on merge |
| Starting work | its thread must be finalized |

## Build BUILD

Template: [templates/build.md](../templates/build.md). `from` is the threads (and fix tasks) included; `commit` must be on main.

| Section | Who writes it |
|---|---|
| `## Get and run` `## Includes` `## Change summary` `## Known issues` `## Playtest focus` `## Automated tests` | the integration Agent |
| `## Playtest log` | humans jot it down, Agents organize; one `### playtester · date · setting` per session, keeping people's own words, answering the PQs one by one |
| `## Feedback` | the playtest analysis Agent: `./loom add BUILD-xxxx fb …`; everyday problem reports are appended by `./loom report`. One per line `- FB-n [critical/major/minor] symptom (how many times, from whom)[ (at <commit>)] | suggestion: to-fix / new thread / ignore — reason` |
| Destination at the end of each FB | **human** triage, written by command: `→ to-fix (who)` (with `, TASK-xxxx` appended after planning bundles it) / `→ THREAD-xxxx (triaged by who)` / `→ ignore: reason (who)` |
| `## Playtest conclusion` | the playtest analysis Agent: overall answer to each PQ |

| Rules | |
|---|---|
| entering `feedback` | `## Playtest log` and `## Feedback` have real content |
| entering `triaged` | `triaged_by` filled by a human; every `FB-n` has a `→` destination |
| Becoming a version | `./loom release <version> <BUILD-ID>`: already `triaged`, with no `[critical]` feedback |
| Fixes included in this release | computed by `./loom show BUILD-x`: fix tasks in this build's commits but not in the previous build's |

**Every change request that doesn't come from the spec is recorded as feedback.** `./loom report "<symptom>"` attaches to the build the human was playing (`--build`), or the latest if unspecified; when what was seen isn't a build (running main locally, in development), add `--at <commit>`; when there's no build yet, create the first one for main — only then is a new build made. Problems seen in a prototype aren't feedback; they go to the thread's tuning log or open questions. What a human asks for in person (`--said-by <human> --suggest …`) counts as triaged on the spot; what an Agent finds itself waits for human triage, listed by `./loom next human`. The triage criteria are in `report`'s output: behavior deviates from the spec → to fix; the fix would change the experience or values, or no matching spec entry can be found → new thread; can't tell → hand to a human. A build can sit at `ready` with to-fix items and still be playtested, triaged and released as usual.

**Feedback records only symptoms and feelings; solutions belong to the ideation loop.** Feel and design issues go to a new thread; don't let production change experience values directly — that would bypass prototype validation.

## Decision ADR

Template: [templates/decision.md](../templates/decision.md). Records long-lived decisions across features (tech choices, art direction, scope): `./loom new decision "<title>"`.

## Project context `project/`

- `vision.md`: vision, design pillars, target players, what it won't do — the basis for every Agent's value judgments.
- `tech-stack.md`: engine, directory conventions, **build / run / test / package commands**, code conventions. The framework is engine-agnostic; everything engine-related is written here.
- `glossary.md`: game terms, so humans and Agents use the same words.

For a full example see [examples/](../examples/).
