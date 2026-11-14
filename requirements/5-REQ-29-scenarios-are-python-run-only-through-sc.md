---
id: REQ-29
title: Scenarios are Python, run only through scenarios/run, and a failed step names itself
status: done
priority:
about: [scenario, acceptance]
owner: developer
design_by: quantuzo
scenarios_by: quantuzo
from: []
created: 2026-11-14
updated: 2026-11-14
basis_design: f9d2c1a1e065baa9
basis_scenarios: 02c78f084282bb5c
merged: main@0c9de0b533a4
---

# REQ-29 Scenarios are Python, run only through scenarios/run, and a failed step names itself

<!-- One requirement = the full record of one thing from wanted to done.
     wanted ⟨Confirm design⟩⟨Approve scenarios⟩ → building → done; dropped. Claiming only records who (owner), in wanted or building.
     priority (what goes first) is set only by humans; about lists which concepts it's about, using words already in the design and deliverables. -->

## Wanted <!-- @want -->
<!-- The current state and what's wanted (what humans can see, not how it's done). A few sentences, self-contained, understandable without other files. -->
Raised by: quantuzo, 2026-11-14

Current state: the 46 scenarios, their helper library and `scenarios/run` are shell. Two things went wrong while a mid-tier model worked on FIX-1, FIX-2 and FIX-3. It ran scenario files directly with `bash` instead of through `scenarios/run`, so they ran without the world `run` builds for them (the temporary upstream, the fresh game repository, the example project, the run's own cache). And when a step in the middle of a shell scenario fails, the script carries on unless that very line has its own `|| fail`, so the failure is hard to spot. One scenario has been hiding a real problem this way: `fresh-game.sh` passes while checking zero deliverables.

Wanted: every scenario is Python, and new ones are written in Python only. A scenario runs only through `scenarios/run`; started any other way it refuses and says how to run it. A step that fails stops the scenario and the report says which step, what it ran and what came out.

## Said <!-- @said -->
<!-- The human's own words, in order, not paraphrased; also record changes of mind midway and rejected proposals. ./loom add <ID> said text="…" by=<human> -->
- 2026-11-14 之前我们很担心弱模型的工作能力，果然发生了这种情况，一个中等模型还不是弱模型,在执行FIX 1 2 3的时候，没有使用scenarios/run命令，而是直接bash 执行了脚本。同时暴露出了一个问题，shell脚本中间步骤执行错误的话，不好识别。所以你看是不是把我们的场景脚本全部迁移成python，之后也都用python会比较好。另外在python里解决执行环境验证，只允许run调用，而不允许直接执行。 (quantuzo)
- 2026-11-14 需求29因为涉及到迁移，所以补充一句，不需要保留任何的兼容，然后直接帮我确认设计. FIX4的5 6规则也同意，同样我确认同意你的看法，推进到可以落地 (quantuzo)

## Open questions <!-- @questions -->

## Design <!-- @design -->
<!-- The principles that decide the essence and their why, or pointers to the sections in design/ (point to the sections). What the human confirms is this section as it was at the time; if it changes, it must be confirmed again. -->
### One language: Python

`scenarios/run`, the helper library and every file in `scenarios/` and `scenarios/todo/` become Python, standard library only, like the engine. The command stays `scenarios/run [name…]`; scenario files are `scenarios/<name>.py`; the library is `scenarios/lib.py`. Nothing of the shell form is kept (the human's instruction: no compatibility at all): the `.sh` files and the shell `lib` are deleted in the same change, `run` doesn't accept a `.sh` scenario, and there is no dual mode, no adapter and no transition period. Afterwards the repository reads as if scenarios had always been Python.

Why: in shell a failed command is ignored unless its own line guards it, so safety depends on never forgetting a guard, on every line, forever. Python's default is the opposite: what isn't handled stops the program. The scenarios already lean on Python for what shell can't do (JSON, HTTP to the page).

### A step that fails stops the scenario and names itself

A scenario reaches commands only through `scenarios/lib.py`: `loom(*args, input=None, env=None)` runs `./loom` in the current directory, `ex(*args)` runs it in the example project, `git(*args)`, `sh(cmd)`; each returns the output text and raises when the command exits non-zero. `refused(…)` takes the same arguments (a function name in front: `refused(loom, "set", …)`), fails if the command succeeds, and returns the output so the scenario can check what the refusal says. `fail(message)` states a violated check. The existing helpers (`framework`, `verify`, `by_hand`, `thread_in_review`, `jget`) keep their meaning. `run` prints FAIL with the scenario's `# Scenario:` and `# Checks:` lines as today, then the scenario file and line of the step, the command, its exit code and its output.

Why: the reader of a failure should see the step that broke, not a later check that happens to trip over it, and never a PASS.

### Only `scenarios/run` runs a scenario

`run` sets a mark in the environment of the processes it starts; `lib.py` looks for it when imported. Without the mark nothing runs: it prints `run it as: scenarios/run <name>` and exits non-zero. A scenario has no other way to reach a command than `lib.py`, so there is nothing to run by accident.

Why: a scenario started directly acts on whatever directory it's in, with the machine's own engine cache and jitr profile, and its result means nothing. The refusal is the rule delivered at the moment it's needed; it is guidance, not a lock, and nothing defends against setting the mark by hand.

### The migration keeps what was approved

Each scenario is translated one to one: same name, same `# Scenario:`, `# Checks:` and `# Approved:` lines, same steps, same checks. The human approves the translated set once, as this requirement's Scenarios section. Steps that were failing unnoticed will surface in translation. When one does because the product doesn't do what the scenario says, it is posted as a defect; the translation doesn't weaken a scenario to get past it.

The texts that tell an Agent how to write and run scenarios (the developer role, the loom-dev scenario rule, `README.md`, `AGENTS.md`) say Python. Records of finished requirements keep the file names of their time.

### Not in this requirement

- Speed (shared fixtures, running in parallel, verifying a tree once): that is REQ-28. It builds on the Python `run`, so it comes after this.

## Scenarios <!-- @scenarios -->
<!-- The scenarios accepting it: files in scenarios/todo/, one per line, each with one sentence on the behavior it guards. What the human approves is this section as it was at the time. -->
- scenarios/todo/python-only-through-run.py: a scenario started any way but scenarios/run runs no step, says to use scenarios/run, and fails; the same scenario started by run works. `lib.py` exports the mark's name as `RUN_MARK` (an environment variable that only run sets).
- scenarios/todo/failed-step-names-itself.py: a failing step in the middle stops the scenario; the report gives file and line, command, exit code and output; `refused(…)` fails when the command succeeds and hands back the refusal text.
- scenarios/todo/scenarios-all-python.py: no `.sh` file and no shell `lib` remain under `scenarios/`, `scenarios/run` and `scenarios/lib.py` are Python, and `run` refuses a `.sh` scenario.
- Every existing scenario, translated one to one to `scenarios/<name>.py` (same name, same `# Scenario:`, `# Checks:`, `# Approved:` lines, same steps and checks), the old `.sh` files deleted in the same change. Approving this section approves the translated set.

The helper names the new scenarios use (`loom`, `ex`, `git`, `sh`, `refused`, `fail`, `RUN_MARK`, and `framework`, `verify`, `by_hand`, `thread_in_review`, `jget` carried over) are the library's contract; the scenarios in `scenarios/todo/` are drafts against it and are corrected as the library is written, the human re-approving only if a check's meaning changes.

